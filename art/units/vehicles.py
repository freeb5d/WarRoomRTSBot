"""Tanks and vehicles for all six armies, sculpted part by part. Same size, pivot and muzzle as src/units/vehicles.js, so the game's rules fit.
python vehicles.py <out> <army> [types]"""
import os, sys, math, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, bpy, bmesh
from PIL import Image
import blocks
from blocks import *
out, army = sys.argv[1:3]; only = sys.argv[3:]; os.makedirs(out, exist_ok=True); pi = math.pi
CAMO = 11 + ['iran', 'usa', 'china', 'russia', 'israel', 'ukraine'].index(army)
A = dict(
 iran=dict(c='#3f9b4f', base='#a48d66', dark='#5d4c35', hub='#86734f', cab='bonnet'), usa=dict(c='#3f78c9', base='#868d92', dark='#464d53', hub='#6a7177', cab='flat'),
 china=dict(c='#d23b30', base='#5d7250', dark='#33422f', hub='#4b5f40', cab='tall'), russia=dict(c='#8b5fbf', base='#495740', dark='#272e24', hub='#3b4835', cab='nose'),
 israel=dict(c='#2fb3c4', base='#87826a', dark='#4f4c3d', hub='#747059', cab='slant'), ukraine=dict(c='#e8b820', base='#697050', dark='#383d2c', hub='#555c3f', cab='old'))[army]
C, BASE, DARK, HUB = A['c'], A['base'], A['dark'], A['hub']
GUN, RUB, GLASS, STEEL, LAMP, SKIN, RED = '#35373a', '#2f2e2b', '#1c2c38', '#585b5d', '#f3e7bd', None, '#a02c22'
two = (-1, 1)

# ---------- shapes ----------
def solid(pts, col=SKIN, k=GRAIN, bev=.035):
    """convex body around the points, its edges broken; no colour = the army's camouflage"""
    if col is None: col, k = '#ffffff', CAMO
    bm = bmesh.new(); [bm.verts.new(p) for p in pts]; r = bmesh.ops.convex_hull(bm, input=bm.verts); bmesh.ops.delete(bm, geom=list({v for v in r['geom_interior'] + r['geom_unused'] if isinstance(v, bmesh.types.BMVert)}), context='VERTS')
    bmesh.ops.dissolve_limit(bm, angle_limit=.03, verts=bm.verts, edges=bm.edges)
    if bev: bmesh.ops.bevel(bm, geom=list(bm.edges), offset=bev, segments=1, affect='EDGES', profile=.5, clamp_overlap=True)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bmesh.ops.triangulate(bm, faces=bm.faces); V, N, I = [], [], []
    for f in bm.faces: I.append([len(V), len(V) + 1, len(V) + 2]); V += [v.co[:] for v in f.verts]; N += [f.normal[:]] * 3
    bm.free(); V, N = np.array(V), np.array(N); _, a, b = np.unique(np.round(np.c_[V, N], 3), axis=0, return_index=True, return_inverse=True); emit(V[a], N[a], b.ravel()[np.array(I)], col, k, .03)
def bx(w, h, d, col=SKIN, x=0, y=0, z=0, k=GRAIN, ch=.025, **o):
    if col is None: col, k = '#ffffff', CAMO
    box(w, h, d, col, x, y, z, k, ch=ch, cell=9, **o)
def loft(P, w, col=SKIN, x=0, bev=.035, **o):
    """side view [(z, y) or (z, y, width)] made w wide; convex"""
    solid([(x + s * (p[2] if len(p) > 2 else w) / 2, p[1], p[0]) for p in P for s in two], col, bev=bev, **o)
def plan(E, y0, y1, col=SKIN, s=1, dz=0, bev=.035, x=0):
    """right half of a top view [(x, z)], shrunk towards the top"""
    solid([(x + q * a * f, y, b * f + (dz if y == y1 else 0)) for a, b in E for q in two for y, f in ((y0, 1), (y1, s))], col, bev=bev)
def cyl(r, l, col, x, y, z, axis='z', n=12, r2=None, c=.02, **o):
    """turned along an axis, starting at the point"""
    r2 = r if r2 is None else r2; c = min(c, r * .4); turn([(0, 0), (r - c, 0), (r, c), (r2, l - c), (r2 - c, l), (0, l)], col, x, y, z, n, rx=pi / 2 if axis == 'z' else 0, rz=-pi / 2 if axis == 'x' else 0, k=GRAIN, **o)
def bolts(pts, axis='x', r=.028, col=STEEL):
    for x, y, z in pts: s = .02; bx(*((s, r * 2, r * 2) if axis == 'x' else (r * 2, s, r * 2) if axis == 'y' else (r * 2, r * 2, s)), col, x, y - (r if axis != 'y' else 0), z, ch=0)
def grille(w, d, x, y, z, n=7, col=None):
    bx(w, .05, d, '#1d1f1e', x, y, z); [bx(w * .94, .045, d / n * .5, col or HUB, x, y + .04, z - d / 2 + d * (i + .5) / n, rx=-.35, ch=0) for i in range(n)]
    for s in two: bx(.05, .1, d + .06, col or HUB, x + s * w / 2, y, z, ch=.01); bx(w, .1, .05, col or HUB, x, y, z + s * d / 2, ch=.01)
def aerial(x, y, z, h=1.8): drum(.06, .16, GUN, x, y, z, 8, c=.01); rod((x, y + .1, z), (x, y + h, z - .3), .016, GUN, 4)
def lampbox(x, y, z, s=1): cyl(.13, .14, DARK, x, y, z - .1, n=10); cyl(.105, .02, LAMP, x, y, z + .035, n=10, c=.005); [rod((x - .17 * s, y - .16, z + .02), (x - .17 * s, y + .17, z + .1), .014, STEEL, 4), rod((x - .17 * s, y + .17, z + .1), (x + .17 * s, y + .17, z + .1), .014, STEEL, 4), rod((x + .17 * s, y + .17, z + .1), (x + .17 * s, y - .16, z + .02), .014, STEEL, 4)]
def cable(pts): pipe(pts, .028, '#3d3f3e', n=5, bend=.12)
def hatch(x, y, z, r=.33, scopes=5, front=0):
    turn([(r * 1.18, 0), (r * 1.18, .09), (r, .11), (r * .96, .16), (r * .5, .2), (0, .2)], '#ffffff', x, y, z, 14, k=CAMO); bx(.07, .05, r * .8, STEEL, x + r * .3, y + .19, z, ch=.01); cyl(.045, r * 1.1, STEEL, x - r * .55, y + .13, z - r * .95, 'x', 6)
    for i in range(scopes):
        a = front + (i - (scopes - 1) / 2) * .55
        with at(x + math.sin(a) * r * 1.28, y, z + math.cos(a) * r * 1.28, a): bx(.17, .16, .12, DARK, 0, 0, 0, ch=.01); bx(.12, .07, .012, '#4d7183', 0, .07, .064, ch=0)
def mg(x, y, z, l=1.25, ry=0, shield=False):
    with at(x, y, z, ry):
        rod((0, -.25, 0), (0, .05, 0), .035, STEEL, 6); bx(.13, .17, .55, GUN, 0, .0, -.1); bx(.06, .16, .16, GUN, 0, -.08, -.42); cyl(.032, l - .2, GUN, 0, .1, .15, n=7); cyl(.05, .13, GUN, 0, .1, l - .15, n=7); [cyl(.045, .03, GUN, 0, .1, .28 + i * .11, n=7, c=.005) for i in range(4)]; bx(.2, .2, .3, '#59603f', .2, -.06, -.05)
        if shield:
            for s in two: solid([(s * a, b, .2 - c) for a, b, c in ((.09, -.3, 0), (.42, -.28, -.1), (.42, .2, -.12), (.09, .26, 0), (.09, -.3, .03), (.42, -.28, -.07), (.42, .2, -.09), (.09, .26, .03))], bev=.008)
def smoke(x, y, z, s, n=4):
    for i in range(n):
        with at(x + s * i * .1, y + (i % 2) * .1, z - i * .16, s * (.35 + i * .1), -.7): turn([(0, 0), (.075, 0), (.085, .03), (.085, .32), (.06, .32), (.06, .29), (0, .29)], DARK, n=8, k=GRAIN)
    bx(.1, .1, n * .17, DARK, x + s * .1, y - .06, z - n * .07, ry=-s * .5)
def pack(x, y, z, w=.5, h=.3, d=.35, col='#7a6f4c', ry=0):
    with at(x, y, z, ry): box(w, h, d, col, 0, 0, 0, GRAIN, ch=min(w, h, d) * .28, cell=9); [bx(.04, h + .015, d + .015, '#3c3524', q * w * .28, 0, 0, ch=.01) for q in two]
def roll(x, y, z, l=.9, r=.13, col='#6f6847'): cyl(r, l, col, x - l / 2, y, z, 'x', 9, c=.05); [cyl(r + .01, .05, '#3c3524', x + q * l * .3 - .02, y, z, 'x', 9, c=.004) for q in two]
def basket(w, h, d, x, y, z, stuff=True):
    for q in (0, .5, 1):
        P = [(x - w / 2, y + h * q, z + d / 2), (x - w / 2, y + h * q, z - d / 2), (x + w / 2, y + h * q, z - d / 2), (x + w / 2, y + h * q, z + d / 2)]; [rod(a, b, .02, STEEL, 4) for a, b in zip(P, P[1:])]
    n = max(3, round(w / .4)); [rod((x - w / 2 + w * i / n, y, z - d / 2), (x - w / 2 + w * i / n, y + h, z - d / 2), .016, STEEL, 4) for i in range(n + 1)]; bx(w, .03, d, DARK, x, y - .02, z, ch=0)
    if stuff:
        q = x - w / 2 + .12; i = 0
        while q < x + w / 2 - .3: l = [.5, .38, .62][i % 3]; l = min(l, x + w / 2 - q - .06); pack(q + l / 2, y + .01, z, l, h * (.8 + .35 * (i % 2)), d * .75, ['#7a6f4c', '#5f6142', '#8a7a55'][i % 3], rnd.normal(0, .05)); q += l + .04; i += 1
def sight(x, y, z, w=.42, h=.4, d=.45, col=None, glass='#33586b'):
    turn([(w * .55, 0), (w * .5, .08), (0, .08)], DARK, x, y, z, 12, k=GRAIN); bx(w, h, d, col, x, y + .07, z, ch=.04); bx(w * .72, h * .55, .015, glass, x, y + .07 + h * .25, z + d / 2 + .003, ch=0); bx(w * .9, .03, .14, DARK, x, y + .07 + h * .85, z + d / 2 + .05, ch=0)
def gun(l, y, z, r, sleeve=.45, brake=False, evac=True, x=0, col=GUN):
    """barrel with its cooling jacket, straps, fume extractor and muzzle"""
    a, b = z + l * (sleeve - .06), z + l * (sleeve + .12); cyl(r * 1.35, a - z, SKIN or HUB, x, y, z, n=14, r2=r * 1.25)
    if evac: turn([(r * 1.2, 0), (r * 1.85, .12), (r * 1.85, b - a - .12), (r * 1.15, b - a)], HUB, x, y, a, 14, rx=pi / 2, k=GRAIN)
    else: cyl(r * 1.25, b - a, HUB, x, y, a, n=14, r2=r * 1.2)
    cyl(r * 1.18, z + l - b, HUB, x, y, b, n=14, r2=r); [cyl(r * 1.42, .05, DARK, x, y, q, n=14, c=.008) for q in np.r_[np.linspace(z + .35, a - .15, 3), np.linspace(b + .25, z + l - .45, 3)]]
    if brake: cyl(r * 1.7, .5, GUN, x, y, z + l - .5, n=12, c=.05); [bx(r * 3.5, r * 1.1, .1, '#151617', x, y - r * .55, z + l - .38 + q * .19, ch=0) for q in (0, 1)]
    else: cyl(r * 1.25, .14, GUN, x, y, z + l - .14, n=14); bx(.05, .07, .12, GUN, x, y + r, z + l - .14, ch=.01)
    turn([(r * .72, 0), (0, .001)], '#0b0b0c', x, y, z + l + .002, 12, rx=pi / 2)
def flash(w, h, x, y, z, s=1, ry=None, rx=0):
    """small team-coloured plate on a side"""
    with at(x, y, z, s * pi / 2 if ry is None else ry, rx): bx(w, h, .03, C, 0, -h / 2, 0, ch=.008); [bx(w + .05, .03, .035, DARK, 0, q * h / 2 - .015, 0, ch=0) for q in two]

# ---------- running gear ----------
def tracks(x, w, L, h, n, zc=0, wheel=None):
    r = wheel or h * .36; e = h * .33
    for s in two:
        F, B_ = zc + L / 2 - e - .02, zc - L / 2 + e + .02; top = h - .05; Yf = h - e - .02
        P = [(B_ + .55, .04), (F - .75, .04)]; P += [(F + e * math.cos(a), Yf + e * math.sin(a)) for a in np.linspace(-.9, pi / 2, 6)]; P += [(zc + L * q, top - .035 * (i % 2)) for i, q in enumerate((.25, .1, -.05, -.2))]; P += [(B_ - e * math.cos(a), Yf + e * math.sin(a)) for a in np.linspace(pi / 2, -.9, 6)]
        P = np.array(P + P[:1]); d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; m = round(d[-1] / .2)
        for i in range(m):
            t = (i + .5) / m * d[-1]; z, y = np.interp(t, d, P[:, 0]), np.interp(t, d, P[:, 1]); j = min(np.searchsorted(d, t), len(P) - 1); v = P[j] - P[j - 1]; a = math.atan2(v[1], v[0])
            with at(s * x, y, z, 0, -a): bx(w, .055, .165, '#34332f', 0, -.03, 0, k=0, ch=0); bx(w * .9, .035, .05, '#4a4842', 0, -.06, 0, k=0, ch=0)
        bx(w * .55, h * .62, L - 1.5, '#1c1c1a', s * (x - w * .1), h * .2, zc, ch=0)
        for i in range(n):
            z = B_ + .62 + (F - B_ - 1.42) * i / (n - 1)
            with at(s * (x - w * .28), r + .07, z, 0, 0, -s * pi / 2): turn([(r, 0), (r, w * .66), (r * .84, w * .68), (r * .8, w * .58), (r * .36, w * .5), (r * .34, w * .72), (r * .2, w * .76), (0, w * .76)], HUB, n=14, k=0, var=.02); turn([(r * 1.0, .02), (r * 1.02, w * .64), (r * .86, w * .685)], '#252523', n=14)
        for z, q in ((F, 0), (B_, 1)):
            with at(s * (x - w * .28), Yf, z, 0, 0, -s * pi / 2):
                turn([(e * .86, 0), (e * .86, w * .6), (e * .6, w * .64), (e * .3, w * .56), (e * .28, w * .72), (0, w * .72)], HUB, n=12, k=0)
                if q: [bx(.07, w * .5, .1, '#4a4842', math.cos(a) * e * .9, w * .1, math.sin(a) * e * .9, ry=-a, ch=0) for a in np.arange(9) * 2 * pi / 9]
def skirts(x, y, h, L, z, n, low=0, col=None):
    """side armour in plates; every plate has its own bolts"""
    for s in two:
        for i in range(n):
            l = L / n; zz = z - L / 2 + l * (i + .5); solid([(s * (x + a), yy, zz + q * (l / 2 - .015)) for a in (0, .07) for yy, e in ((y - h / 2 - low * (i % 2) * .06, 0), (y + h / 2, 0)) for q in two], col, bev=.012); bolts([(s * (x + .075), y + h * .32, zz + q * l * .32) for q in two])
        [bx(.05, .06, .14, STEEL, s * (x + .02), y + h / 2, z - L / 2 + L * (i + .5) / n, ch=0) for i in range(n)]

def hull(W=3.7, R=3.5, N=3.6, f=1.5, top=1.75, nose=1.15, wheels=6, era=(0, 0), skirt=4, low=0, deck=True):
    nw = W - 1.62; L = R + N; x = W / 2 - .4; zk = max(f + .1, N - 1.2); yk = top + (nose - top) * (zk - f) / (N - f)
    tracks(x, .72, L + .06, 1.14, wheels, (N - R) / 2)
    loft([(-R + .15, .48), (N - 1.0, .48), (N - .22, .95), (N - .1, nose - .04), (f, top - .1), (-R, top - .2), (-R, .95)], nw, DARK if False else SKIN)       # the tub between the tracks
    loft([(-R + .02, 1.17), (-R + .02, top - .13), (f, top), (zk, yk), (zk, 1.17)], W - .06)                                      # upper hull above the tracks
    loft([(f - .2, top - .2), (f, top + .002), (N, nose), (N - .12, nose - .16)], nw - .03)                          # the sloped front plate
    slope = math.atan2(top - nose, N - f); P = lambda t, lift=0: (top + (nose - top) * t + lift * math.cos(slope), f + (N - f) * t + lift * math.sin(slope))
    for s in two:
        solid([(s * (x + q * .37), y, z) for q in two for y, z in ((yk, zk - .02), (yk - .05, zk - .02), (.98, N + .02), (.94, N), (1.0, N - .02))], bev=.01); bx(.66, .3, .03, RUB, s * x, .62, N + .02, rx=.12, ch=.008)         # front mudguard and its rubber flap
        bx(.66, .42, .03, RUB, s * x, .62, -R - .02, ch=.008); lampbox(s * (nw / 2 - .2), nose + .13, N - .2); bx(.12, .16, .2, STEEL, s * (nw / 2 - .32), .72, N - .22); turn([(.05, 0), (.09, 0), (.09, .05), (.05, .05)], STEEL, s * (nw / 2 - .32), .76, N - .1, 10, rz=pi / 2)
        bx(.16, .09, .05, RED, s * (W / 2 - .3), 1.3, -R - .005, ch=.01); bx(.09, .09, .05, LAMP, s * (W / 2 - .48), 1.3, -R - .005, ch=.01)
        bx(.5, .22, .95, None, s * (W / 2 - .3), top - .06, -R + 2.0); bolts([(s * (W / 2 - .045), top + .06, -R + 2.0 + q * .3) for q in two]); bx(.42, .18, .75, HUB, s * (W / 2 - .3), top - .04, .45); [bx(.06, .06, .3, STEEL, s * (W / 2 - .1), top + .13, .45 + q * .2, ch=.01) for q in two]
        cable([(s * (nw / 2 + .3), top + .03, f - .35), (s * (nw / 2 + .3), top + .03, -.6), (s * (nw / 2 + .12), top + .03, -1.05)])
    r, c = era
    for i in range(r):
        for j in range(c): y, z = P(.27 + .68 * (i + .5) / r, .0); w = nw * .92 / c; bx(w - .045, .13, (N - f) * .68 / r / math.cos(slope) - .05, None if (i + j) % 3 else HUB, (j - (c - 1) / 2) * w, y, z, rx=slope, ch=.02)
    y, z = P(.13); bx(nw * .96, .1, .06, DARK, 0, y - .02, z, rx=slope)
    hatch(.5, top - .01, f - .42, .27, 3)
    if deck:
        for s in two: grille(.98, .9, s * .62, top - .14, -R + .62, 7); grille(.98, .5, s * .62, top - .1, -R + 1.5, 4)
        [bx(.16, .3, .07, HUB, -.9 + i * .3, .85, -R - .02, ch=.01) for i in range(7)]; bx(W * .42, .16, .1, DARK, 0, 1.25, -R - .03); [cyl(.1, .22, '#2a2523', s * .95, 1.42, -R - .16, n=9) for s in two]
    if skirt: skirts(W / 2 - .03, 1.1, .5, R + N - 1.15, (N - R) / 2 - .12, skirt, low)
    rod((-W / 2 + .3, top + .04, -.95), (-W / 2 + .3, top + .04, .05), .022, '#7a5a38', 5); bx(.2, .03, .26, STEEL, -W / 2 + .3, top + .02, .12, ch=.008)                             # shovel

# ---------- tanks: hull arguments, turret pivot, turret ----------
def ringbase(r=1.3): drum(r, .16, DARK, 0, -.13, 0, 24, c=.02)
def era_wall(E, h, y, n, t=.1, s=1, hue=None):
    """bricks along a stretch of wall from E[0] to E[1] (x, z)"""
    (x0, z0), (x1, z1) = E; L = math.hypot(x1 - x0, z1 - z0); ry = math.atan2(-(z1 - z0), (x1 - x0))
    for i in range(n): q = (i + .5) / n; [bx(L / n - .035, h, t, hue if (i % 3 == 1) else None, m * (x0 + (x1 - x0) * q), y, z0 + (z1 - z0) * q, ry=ry * m, ch=.02) for m in two]
def T_iran():
    E = [(.42, 2.15), (1.45, .7), (1.45, -1), (1, -1.85)]; plan(E, 0, .85, s=.76, dz=-.15); bx(1.0, .42, .9, None, 0, .22, 1.55); gun(4.6, .45, 1.6, .115, brake=False)
    era_wall([(.55, 2.08), (1.45, .82)], .3, .08, 4, .14); era_wall([(.5, 1.82), (1.3, .7)], .28, .42, 4, .14, hue=HUB)
    for s in two: smoke(s * 1.32, .5, .3, s); flash(.75, .26, s * 1.44, .33, -.85, s, rx=-.35)
    hatch(.48, .84, -.45, .34); hatch(-.5, .84, -.75, .27, 0); mg(.48, 1.32, -.25); sight(-.5, .84, .25); bx(.3, .22, .4, DARK, .15, .84, .55); basket(2.0, .42, .55, 0, .28, -2.05); aerial(.85, .8, -1.35); aerial(-.85, .8, -1.35, 1.3)
def T_usa():
    E = [(1.15, 1.72), (1.72, 1), (1.7, -1.9), (1.5, -2.15)]; plan(E, 0, .85, s=.88, dz=-.06, bev=.05); bx(.95, .56, .75, DARK, 0, .14, 1.55, ch=.06); gun(4.2, .42, 1.8, .135, sleeve=.38); cyl(.05, .5, GUN, .3, .5, 1.85, n=8)
    [bx(.5, .06, .55, HUB, s * .95, .83, .55) for s in two]; [bx(1.2, .05, .7, HUB, 0, .84, -1.45, ch=.015)]; [bolts([(q * .5, .9, -1.45 + z) for q in two for z in (-.27, .27)], 'y')]
    sight(.78, .84, .2, .52, .42, .55); sight(-.35, .84, .75, .3, .34, .3); hatch(-.65, .84, -.45, .36, 6); hatch(.62, .84, -.62, .3, 0); mg(-.65, 1.4, -.2, 1.35, shield=True); mg(.62, 1.22, -.4, 1.05)
    for s in two: smoke(s * 1.58, .48, .75, s, 5); flash(1.05, .24, s * 1.66, .42, -1.0, s, rx=-.2); [rod((s * 1.72, .22 + q * .3, -.1), (s * 1.72, .22 + q * .3, -1.9), .018, STEEL, 4) for q in (0, 1)]
    basket(2.9, .45, .55, 0, .22, -2.45); bx(.6, .5, .5, HUB, .95, .2, -2.42); aerial(-1.15, .8, -1.8, 2.1); aerial(1.15, .8, -1.8, 1.7)
def T_china():
    E = [(.14, 2.4), (1.48, .55), (1.4, -1.5), (.85, -1.85)]; plan(E, 0, .8, s=.8, dz=-.18); bx(.8, .42, .8, None, 0, .2, 1.45); gun(4.5, .42, 1.8, .118, sleeve=.5)
    for s in two: solid([(s * a, y, z) for a, z in ((.32, 2.42), (1.56, .72), (1.5, .5), (.3, 2.1)) for y in (.06, .5)], bev=.025); smoke(s * 1.3, .5, .2, s, 5); basket(.32, .4, 1.25, s * 1.52, .16, -.82, False); [pack(s * 1.52, .17, -.5 - i * .42, .26, .3, .36, ['#6c7049', '#7f7850', '#566040'][i]) for i in range(3)]
    sight(.52, .78, -.02, .55, .4, .5, glass='#7a2f3e'); hatch(-.5, .78, -.4, .34); hatch(.5, .78, -.85, .27, 0); mg(-.5, 1.28, -.2); bx(.6, .06, .5, C, -.05, .79, -1.25); [bolts([(-.05 + q * .24, .86, -1.25 + z) for q in two for z in (-.19, .19)], 'y')]; basket(1.7, .38, .4, 0, .2, -2.0); aerial(.75, .76, -1.5); aerial(-.75, .76, -1.5, 1.4)
def T_russia():
    turn([(0, 0), (1.72, 0), (1.76, .1), (1.66, .4), (1.38, .62), (.95, .78), (.4, .83), (0, .83)], '#ffffff', n=26, k=CAMO, round_=False); bx(.66, .42, .6, DARK, 0, .16, 1.4, ch=.06); gun(4.7, .38, 1.3, .12, sleeve=.55)
    for a in np.r_[-1.5:-.27:5j, .28:1.5:5j]: # wedges of bricks round the front
        with at(math.sin(a) * 1.72, .06, math.cos(a) * 1.68, a): bx(.52, .27, .3, None, 0, 0, 0, rx=-.25); bx(.48, .2, .28, HUB, 0, .3, -.14, rx=-.5)
    [bx(.36, .09, .36, None if i % 2 else HUB, x, .73 - abs(x) * .06, z) for i, (x, z) in enumerate(((-.2, .85), (.22, .85), (-.95, .45), (.98, .42), (-1.0, 0)))]
    hatch(.55, .76, -.25, .33); hatch(-.55, .74, -.5, .28, 0); mg(.55, 1.28, .0); sight(-.55, .74, .45, .36, .32, .4, glass='#7a2f3e'); basket(1.7, .4, .42, 0, .14, -1.78); cyl(.13, 1.6, HUB, -.8, .72, -1.62, 'x', 10)
    for s in two: smoke(s * 1.42, .42, .25, s, 5); flash(.55, .22, s * 1.62, .24, -.85, s, ry=s * (pi / 2 + .5), rx=-.2)
    aerial(-.95, .55, -1.2)
def T_israel():
    E = [(.3, 2.5), (1.55, .1), (1.6, -1.7), (1.2, -2.05)]; plan(E, 0, .9, s=.68, dz=-.33, bev=.045); bx(.75, .4, .7, DARK, 0, .18, 1.6, ch=.06); gun(4.7, .38, 1.7, .125, sleeve=.35)
    for s in two: solid([(s * a, y, z) for a, z, y in ((.55, 2.3, .06), (1.62, .12, .04), (1.62, -.7, .04), (1.32, -.02, .55), (1.32, -.7, .55), (.62, 1.72, .5))], bev=.03); flash(.95, .24, s * 1.5, .3, -1.25, s, rx=-.5); turn([(.26, 0), (.26, .3), (.2, .34), (0, .34)], DARK, s * 1.22, .5, -.95, 12, k=GRAIN); bx(.16, .16, .03, '#4d7183', s * 1.22, .58, -.68, ch=0); smoke(s * 1.15, .62, .1, s)
    hatch(.4, .88, -.72, .36, 6); mg(.4, 1.4, -.5); mg(-.35, 1.2, -.95, 1.0); sight(-.45, .86, -.15, .44, .4, .45); basket(2.3, .42, .5, 0, .2, -2.3); [(rod((-.99 + i * .18, .18, -2.52), (-.99 + i * .18, -.16, -2.5), .012, STEEL, 4), ball(.05, STEEL, -.99 + i * .18, -.19, -2.5, 6)) for i in range(12)]; aerial(.95, .7, -1.6, 2); aerial(-.95, .7, -1.6, 1.6)
def T_ukraine():
    E = [(.85, 1.55), (1.5, .6), (1.4, -1.3), (.95, -1.8)]; plan(E, 0, .75, s=.78); bx(.75, .42, .6, DARK, 0, .16, 1.35, ch=.06); gun(4.5, .4, 1.4, .118); era_wall([(.5, 1.66), (1.5, .66)], .28, .06, 4, .14); era_wall([(.5, 1.45), (1.34, .55)], .24, .37, 3, .13, hue=HUB)
    hatch(.45, .73, -.4, .32); hatch(-.5, .73, -.5, .27, 0); mg(.45, 1.22, -.2, 1.1); sight(-.5, .73, .3, .34, .3, .36); bx(.72, .4, .5, '#7d6a42', -.8, .12, -1.85); bx(.75, .36, .5, DARK, .35, .12, -1.95); roll(.2, .62, -1.95, 1.1)
    w, y, z0, z1 = 3.0, 1.75, -1.7, 1.25                                                                             # the welded roof against drones
    for s in two:
        [rod((s * 1.2, .25, z), (s * 1.42, y, z * 1.02), .035, STEEL, 5) for z in (z0 * .8, -.2, z1 * .75)]; rod((s * 1.45, y, z0), (s * 1.45, y, z1), .035, STEEL, 5); flash(.9, .22, s * 1.36, .36, -.45, s, rx=-.35)
        [rod((s * 1.45, y - .02, z0 + (z1 - z0) * i / 9), (s * 1.62, y - .5, z0 + (z1 - z0) * i / 9), .012, '#6c5f55', 4) for i in range(10)]; rod((s * 1.62, y - .5, z0), (s * 1.62, y - .5, z1), .018, '#6c5f55', 4)
    [rod((-w / 2 + .05, y, z0 + (z1 - z0) * i / 10), (w / 2 - .05, y, z0 + (z1 - z0) * i / 10), .022 if i % 5 else .035, STEEL if i % 2 else '#6c5f55', 4) for i in range(11)]; [rod((-1.4 + i * .35, y + .03, z0), (-1.4 + i * .35, y + .03, z1), .012, '#6c5f55', 4) for i in range(9)]; aerial(1, .7, -1.35)
TANK = dict(iran=(dict(f=1.4, nose=1.1, era=(2, 5), skirt=5), 0, T_iran), usa=(dict(W=3.8, f=1.9, nose=1.2, top=1.7, wheels=7, skirt=7), .1, T_usa), china=(dict(f=1.6, N=3.7, nose=1.1, era=(2, 4), skirt=5), .1, T_china),
 russia=(dict(f=1.7, nose=1.05, top=1.6, R=3.4, era=(3, 5), skirt=6, low=1), .25, T_russia), israel=(dict(W=3.8, f=-.1, nose=1.15, top=1.95, N=3.8, skirt=6, low=1, deck=False), -1, T_israel), ukraine=(dict(f=1.5, nose=1.1, top=1.65, R=3.4, era=(2, 5), skirt=5), .15, T_ukraine))
def tank():
    h, piv, turret = TANK[army]; hull(**h); top = h.get('top', 1.75); R = h.get('R', 3.5)
    if army == 'russia':
        for s in two: cyl(.3, 1.1, HUB, s * .8 - .55, 1.42, -3.62, 'x', 14, c=.05); [cyl(.31, .05, STEEL, s * .8 + q * .3 - .02, 1.42, -3.62, 'x', 14, c=.005) for q in two]
    if army == 'ukraine': cyl(.19, 3.0, '#6b4f33', -1.5, 1.5, -3.55, 'x', 10, c=.03); [cyl(.2, .06, STEEL, q - .03, 1.5, -3.55, 'x', 10, c=.005) for q in two]; roll(-.9, top + .1, -2.2, .8)
    if army == 'israel':  # engine in front: grille on the slope, door at the back
        with at(.95, 1.62, 1.35, 0, .21): grille(.95, .95, 0, 0, 0, 7)
        with at(-.95, 1.62, 1.35, 0, .21): bx(.95, .07, .95, None, 0, 0, 0); bolts([(a * .4, .08, b * .4) for a in two for b in two], 'y')
        bx(1.1, .8, .07, HUB, 0, .72, -R - .02); [bx(.1, .12, .1, STEEL, q * .5, 1.0, -R - .06) for q in two]; [basket(.75, .4, .4, q * 1.2, 1.2, -R - .2) for q in two]
    yield (0, top - .08, piv); ringbase(); turret()

MAKE = dict(tank=tank)
# ---------- surface pictures: the shared ones plus a camouflage for each army ----------
STYLE = dict(iran=('blob', '#a48d66', ['#75543f', '#7c7552'], 3), usa=('block', '#868d92', ['#666e74', '#9da3a5'], 5), china=('block', '#5d7250', ['#37482f', '#8d9670'], 8), russia=('stripe', '#495740', ['#262c24', '#75694d'], 4), israel=('stripe', '#87826a', ['#696450', '#a09a80'], 6), ukraine=('blob', '#697050', ['#9b8c66', '#3c4433'], 9))
def camouflage(n=256):
    out_ = []
    for style, base, extra, seed in STYLE.values():
        r = np.random.default_rng(seed); fy, fx = np.fft.fftfreq(n)[:, None] * n, np.fft.fftfreq(n)[None] * n
        def noise(f0, sx=1, sy=1): f = np.hypot(fx * sx, fy * sy); a = np.fft.ifft2(np.fft.fft2(r.normal(size=(n, n))) * np.exp(-(f / f0) ** 2)).real; return a / a.std()
        c = np.tile(lin(base), (n, n, 1))
        for col in extra:
            a = noise(3.2) if style == 'blob' else noise(4.2, 1, .35) if style == 'stripe' else noise(6)
            if style == 'block': a = np.kron(a[4::8, 4::8], np.ones((8, 8)))
            m = np.clip((a - .62) * (9 if style != 'block' else 99), 0, 1)[..., None]; c = c * (1 - m) + lin(col) * m
        g = noise(30); fine = r.normal(size=(n, n)); c = c * (1 + .035 * g + .02 * fine)[..., None]; chips = noise(26) + .6 * noise(6) > 3.1; c[chips] = c[chips] * .5 + lin('#8b8d8a') * .35; out_.append(np.clip(c, 0, 2))
    return out_
def pictures():
    patterns(f'{out}/patterns.webp'); im = np.concatenate([np.clip(np.sqrt(o / 2), 0, 1) for o in camouflage()]); a = np.concatenate([np.asarray(Image.open('patterns.png').convert('RGB')), np.round(im * 255).astype(np.uint8)]); Image.fromarray(a).save('patterns.png'); Image.fromarray(a).save(f'{out}/patterns.webp', quality=92, method=6); blocks.PERIOD += [4.6] * 6

def main():
    studio(); 'Cube' in bpy.data.objects and bpy.data.objects.remove(bpy.data.objects['Cube']); pictures(); shots = []; import wheels; MAKE.update({k: getattr(wheels, k) for k in ('artillery', 'antiair', 'special', 'harvester', 'dozer')})
    for t in only or list(MAKE):
        if t not in MAKE: continue
        t0 = time.time(); parts.clear(); globals()['rnd'] = blocks.rnd = np.random.default_rng(len(t) * 7 + 3); g = MAKE[t](); piv = next(g, None)
        if not parts: continue # this army walks or flies instead
        o = [finish(out, f'{army}-{t}', '#b1976a', 32, 1.7, 1.0)]
        if piv: parts.clear(); next(g, None); q = finish(out, f'{army}-{t}-gun', None, 32, 1.7, 1.0); q.location = (piv[0], -piv[2], piv[1]); o.append(q)
        for i, (eye, look) in enumerate((((7.5, 7.2, 10.5), (0, .9, .6)), ((-8, 6, -9.5), (0, .9, -.4)))): shot(f'{out}/{t}{i}.png', eye, look, 46, 1000, 720, 40); shots.append(f'{out}/{t}{i}.png')
        [bpy.data.objects.remove(q) for q in o]; print('STEP', army, t, round(time.time() - t0), flush=True)
    if not shots: sys.stdout.flush(); os._exit(0)
    im = [Image.open(s).convert('RGB') for s in shots]; W_ = Image.new('RGB', (2000, 720 * ((len(im) + 1) // 2))); [W_.paste(q, (1000 * (j % 2), 720 * (j // 2))) for j, q in enumerate(im)]; W_.save(f'{out}/sheet-{army}.jpg', quality=88)
    sys.stdout.flush(); os._exit(0)
if __name__ == '__main__':
    sys.modules['vehicles'] = sys.modules['__main__']; main()
