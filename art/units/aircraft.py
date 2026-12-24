"""Jets, helicopters and drones of all six armies, plus the supply pallet. Sizes, rotor pivots and muzzles follow src/units/air.js.
python aircraft.py <out> <army> [types]"""
import vehicles as v
from vehicles import *
AIR, TYRE, HOT = SKIN, '#232323', '#6d625a'


def surface(P, inside, col, k=None):
    """a grid of points [rows][cols][3]; `inside` holds a point within the body for each row, so normals face outwards"""
    if col is None: col, k = '#ffffff', CAMO
    P = np.asarray(P, float); r, c = P.shape[:2]; n = np.cross(np.gradient(P, axis=1), np.gradient(P, axis=0)); C = np.asarray(inside, float).reshape(r, -1, 3); l = np.linalg.norm(n, axis=2, keepdims=True)
    if np.allclose(P[:, 0], P[:, -1]): n[:, 0] = n[:, -1] = n[:, 0] + n[:, -1]; l = np.linalg.norm(n, axis=2, keepdims=True)
    n = np.where(l > 1e-9, n / np.maximum(l, 1e-9), 0); s = np.sign((n * (P - C)).sum(2, keepdims=True)); n = n * np.where(s == 0, 1, s); bad = np.linalg.norm(n, axis=2) < .5; n[bad] = (P - C)[bad] + 1e-6; n /= np.linalg.norm(n, axis=2, keepdims=True)
    i = (np.arange(r - 1)[:, None] * c + np.arange(c - 1)).ravel(); I = np.concatenate([np.stack([i, i + 1, i + c + 1], 1), np.stack([i, i + c + 1, i + c], 1)]); V, N = P.reshape(-1, 3), n.reshape(-1, 3)
    a = np.cross(V[I[:, 1]] - V[I[:, 0]], V[I[:, 2]] - V[I[:, 0]]); ok = np.linalg.norm(a, axis=1) > 1e-9; I, a = I[ok], a[ok]; flip = (a * N[I].sum(1)).sum(1) < 0; I[flip] = I[flip][:, ::-1]; emit(V, N, I, col, GRAIN if k is None else k, .02)
def body(S, col=AIR, n=16, step=4, x=0, k=None):
    """smooth body through sections (z, y, width, height, squareness 2 = round); both ends closed"""
    S = np.array([tuple(s) + (2.3,) * (5 - len(s)) for s in S], float); S = S[np.argsort(S[:, 0])]; T_ = np.gradient(S, axis=0) / np.maximum(np.gradient(S[:, 0])[:, None], 1e-6); Q = []
    for a, b, ta, tb in zip(S, S[1:], T_, T_[1:]): h = b[0] - a[0]; m = max(1, min(step, round(h / .35))); t = (np.arange(m) / m)[:, None]; Q.append((2 * t**3 - 3 * t**2 + 1) * a + (t**3 - 2 * t**2 + t) * h * ta + (3 * t**2 - 2 * t**3) * b + (t**3 - t**2) * h * tb)
    Q = np.concatenate(Q + [S[-1:]]); Q[:, 2:4] = np.maximum(Q[:, 2:4], .01); Q = np.concatenate([[Q[0] * [1, 1, .001, .001, 1]], Q, [Q[-1] * [1, 1, .001, .001, 1]]]); a = np.linspace(0, 2 * pi, n + 1); c, s = np.cos(a), np.sin(a); f = lambda q, e: np.sign(q) * np.abs(q)[None] ** (2 / e[:, None])
    surface(np.stack([x + f(c, Q[:, 4]) * Q[:, 2:3] / 2, Q[:, 1:2] + f(s, Q[:, 4]) * Q[:, 3:4] / 2, np.repeat(Q[:, :1], n + 1, 1)], 2), np.c_[Q[:, 0] * 0 + x, Q[:, 1], np.clip(Q[:, 0], S[1, 0] if len(S) > 2 else S[0, 0] + .01, S[-2, 0] if len(S) > 2 else S[-1, 0] - .01)], col, k)
AERO = np.array([(0, 0), (.02, .42), (.1, .85), (.32, 1), (.65, .62), (.97, .08), (1, 0), (.97, -.08), (.65, -.5), (.32, -.75), (.1, -.65), (.02, -.35), (0, 0)])
def wing(root, tip, t, col=AIR, up=(0, 1, 0), rows=4, tt=None):
    """root and tip = (x, y, z of the leading edge, chord); t = thickness at the root"""
    root, tip = np.array(root, float), np.array(tip, float); tt = t * .45 if tt is None else tt; d = tip[:3] - root[:3]; span = np.linalg.norm(d[:2]); nrm = np.array([-d[1], d[0], 0]) / (span + 1e-9); P, C = [], []
    for q in (*np.linspace(0, .98, rows), 1, 1): e = root + (tip - root) * q; th = (t + (tt - t) * q) * (1 if len(P) < rows else .45 if len(P) == rows else .02); P.append(e[:3] + np.outer(AERO[:, 0] * -e[3], [0, 0, 1]) + np.outer(AERO[:, 1] * th / 2, nrm)); C.append(e[:3] - [0, 0, e[3] * .5])
    C[-1] = C[-1] - d * .05; surface(P, C, col)
    g = np.array([root + (tip - root) * q for q in (.12, .55, .58, .93)]); D_ = '#3b3f40'
    for a, b in ((0, 1), (2, 3)): # the gaps of flaps and ailerons
        for s in two: L = lambda e, c: e[:3] - np.array([0, 0, e[3] * c]) + nrm * s * (np.interp(np.linalg.norm(e[:3] - root[:3]) / np.linalg.norm(d), (0, 1), (t, tt)) * (.33 if s > 0 else .27) + .004); seam([L(g[a], .74), L(g[b], .74)], .035, nrm * s, D_)
def seam(pts, w, n, col='#3b3f40'):
    """a flat dark line lying on a skin"""
    p, q = map(np.array, pts); d = np.cross(q - p, n); d = d / np.linalg.norm(d) * w / 2; surface([[p - d, p + d], [q - d, q + d]], [(p + q) / 2 - np.array(n), (p + q) / 2 - np.array(n)], col, 0)
def band(z, y, w, h, col='#3f4344', x=0, l=.03, e=2.3): body([(z - l, y, w + .012, h + .012, e), (z + l, y, w + .012, h + .012, e)], col, 16, 1, x)
def nozzle(x, y, z, r, l=.75, petals=14):
    turn([(r * .98, 0), (r * 1.0, .1), (r * .8, l), (r * .74, l), (r * .7, l * .3), (r * .55, 0)], HOT, x, y, z, 16, rx=-pi / 2, k=0); turn([(r * .72, 0), (r * .3, .02), (0, .05)], '#120f0e', x, y, z - l * .3, 14, rx=-pi / 2, k=0); turn([(r * .5, 0), (r * .46, .03)], '#c8743a', x, y, z - l * .32, 14, rx=-pi / 2, k=0)
    for i in range(petals): a = 2 * pi * i / petals; rod((x + math.cos(a) * r * 1.01, y + math.sin(a) * r * 1.01, z - .08), (x + math.cos(a) * r * .82, y + math.sin(a) * r * .82, z - l + .02), .022, '#3c3735', 4)
def canopy(z, y, l, w, h, frames=(.38,), col=GLASS):
    """bubble of dark glass with its frame; z = middle"""
    S = [(z - l * .52, y, w * .35, h * .3), (z - l * .3, y + .02, w * .85, h * 1.2), (z, y + .04, w, h * 1.75), (z + l * .25, y - .02, w * .85, h * 1.35), (z + l * .5, y - .12, w * .3, h * .35)]; body(S, col, 14, 4, k=0)
    for q in frames: zz = z - l / 2 + l * (1 - q); w_, h_, y_ = [np.interp(zz, [s[0] for s in S], [s[i] for s in S]) for i in (2, 3, 1)]; body([(zz - .035, y_, w_ + .06, h_ + .06), (zz + .035, y_, w_ + .06, h_ + .06)], DARK, 14, 1)
def rocket(x, y, z, l=2.4, r=.09, col='#d5d5cd', fins=True, tip='#8a8f91'):
    turn([(0, 0), (r * .8, 0), (r, .04), (r, l * .82), (r * .85, l * .9)], col, x, y, z - l / 2, 9, rx=pi / 2, k=0); turn([(r * .88, 0), (r * .5, l * .09), (0, l * .12)], tip, x, y, z - l / 2 + l * .88, 9, rx=pi / 2, k=0); [turn([(r * 1.03, 0), (r * 1.03, .05)], c, x, y, z - l / 2 + l * q, 9, rx=pi / 2, k=0) for q, c in ((.72, '#b99a32'), (.3, '#6b4a2c'))]
    if fins:
        for a in np.arange(4) * pi / 2 + pi / 4:
            with at(x, y, z - l / 2, 0, 0, a): [solid([(q * .008, 0 + r * .5, zz) for q in two for zz in (z0, z0 + d)] + [(q * .008, r + e, zz) for q in two for zz in (z0 + .02, z0 + d * .5)], '#77797a', bev=0) for z0, d, e in ((.03, .32, .17), (l * .58, .26, .12))]
def pylon(x, y0, y1, z, l=1.1): solid([(x + q * .05, y, z + s * l / 2 * f) for q in two for y, f in ((y0, 1), (y1, .75)) for s in two], None, bev=.012)
def tank_(x, y, z, l, r): body([(z - l / 2, y, .04, .04), (z - l * .22, y, r * 1.7, r * 1.7), (z + l * .1, y, r * 2, r * 2), (z + l / 2, y, .04, .04)], None, 12, 3, x)
def lights(x, y, z): [ball(.05, c, s * x, y, z, 6) for s, c in ((1, '#c33a2c'), (-1, '#3fae5a'))]
def stripe(root, tip, a, b, t):
    """team colour across the upper skin of a wing"""
    root, tip = np.array(root, float), np.array(tip, float); P = []
    for q in (a, (a + b) / 2, b): e = root + (tip - root) * q; th = t * (1 - .55 * q); P.append([[e[0], e[1] + np.interp(c, AERO[:7, 0], AERO[:7, 1]) * th / 2 + .012, e[2] - e[3] * c] for c in (.05, .1, .2, .33, .5, .7)])
    P = np.array(P); surface(P, P.mean(1) - [0, 1, 0], C, 0)


JETS = dict(
 usa=dict(N=6, T=-4.6, w=1.9, h=1.3, twin=0, wing=[(.8, 0, 2, 4.4), (4.5, 0, -1.1, 1.7)], stab=[(.9, 0, -3, 2), (3, 0, -4, 1.1)], fin=[(.8, .4, -2, 2.1), (1.75, 2.1, -3.4, 1.1)], intake='slant'),
 china=dict(N=6.6, T=-4.8, w=1.5, h=1.3, twin=.5, wing=[(.7, -.1, .9, 5.2), (4.5, -.1, -3.2, 1)], canard=[(.65, .3, 3.6, 1.5), (2.2, .4, 2.3, .6)], fin=[(.8, .4, -2.8, 2), (1.5, 2, -4.3, .9)], intake='box'),
 russia=dict(N=7, T=-5, w=1.5, h=1.4, twin=1, wing=[(.9, 0, 2.8, 5.4), (5.4, 0, -2, 1.4)], stab=[(1.3, 0, -3.6, 2.2), (3.6, 0, -5.4, 1)], fin=[(1.35, .4, -2.7, 2.6), (1.45, 2.9, -4.8, 1.1)], intake='pod', sting=1),
 israel=dict(N=6.4, T=-4.4, w=1.4, h=1.4, twin=0, wing=[(.6, -.25, 1.8, 5.6), (4.3, -.25, -2.9, .8)], canard=[(.6, .35, 3.1, 1.2), (1.8, .4, 2.3, .5)], fin=[(0, .5, -1.5, 2.9), (0, 2.8, -3.7, 1.1)], intake='side'),
 ukraine=dict(N=6.4, T=-4.4, w=1.4, h=1.3, twin=.8, wing=[(.8, 0, 2.6, 4.7), (4.6, 0, -1.4, 1.5)], stab=[(1.1, 0, -3.1, 1.9), (3.1, 0, -4.7, .9)], fin=[(1.1, .4, -2.2, 2.3), (1.4, 2.4, -4, 1)], intake='pod'))
def aircraft():
    if army not in JETS: return
    j = JETS[army]; N, T, w, h, tw = j['N'], j['T'], j['w'], j['h'], j['twin']; R, Tp = j['wing']; e = max(tw, .35); m = lambda p, s: (p[0] * s, *p[1:]); sq = 3.2 if army in ('usa',) else 2.5
    body([(T + .5, 0, w * (.6 if tw else .8), h * .6, sq), (-2.6, 0, w * .95, h * .85, sq), (-.6, .04, w * 1.05, h * .97, sq), (2.2, .05, w, h, sq), (4.2, 0, w * .76, h * .82), (N - 1.1, -.08, w * .46, h * .48), (N - .95, -.08, w * .42, h * .43)]); turn([(w * .215, 0), (w * .17, .35), (w * .09, .72), (.02, .95), (0, .97)], '#53585a', 0, -.08, N - .95, 14, rx=pi / 2, k=0, round_=True); rod((0, -.08, N), (0, -.08, N + .45), .018, STEEL, 5)
    for z in (N - 1.5, 1.4, -1.5): q = np.interp(z, (T + .5, -.6, 2.2, 4.2, N - 1.1), (.7, 1.05, 1, .76, .46)); band(z, .03 if z < 3 else -.02, w * q, h * min(1, q * .97 if z < 3 else q), l=.012, e=sq)
    body([(T + 1.2, h * .33, .5, .35), (-1.5, h * .42, .75, .55), (1.4, h * .46, w * .5, .7), (2.4, h * .46, w * .45, .55)], None, 12)   # the spine behind the cockpit
    canopy(3.45, h * .4, 3.1, w * .56, .5, (.3, .62) if army in ('israel', 'ukraine') else (.34,)); cyl(.05, .1, DARK, .16, h * .42, 4.95, 'z', 6)
    for s in two:
        wing(m(R, s), m(Tp, s), .32); stripe(m(R, s), m(Tp, s), .7, .84, .32); lights(Tp[0], Tp[1], Tp[2] - Tp[3] * .3) if s > 0 else None
        solid([(s * a, y + R[1], z) for y in (-.06, .06) for a, z in ((w * .38, R[2] + 1.8), (w * .5, R[2] - .2), (R[0] + .55, R[2] - .55), (w * .3, R[2] - .6))], None, bev=.02)           # leading edge root
        if 'stab' in j: wing(m(j['stab'][0], s), m(j['stab'][1], s), .18, rows=3)
        if 'canard' in j: wing(m(j['canard'][0], s), m(j['canard'][1], s), .14, rows=3)
        f0, f1 = j['fin']
        if f0[0]: wing(m(f0, s), m(f1, s), .2, rows=3); q = [f0[i] + (f1[i] - f0[i]) * .72 for i in range(4)]; flash(.72, .4, s * (q[0] + .09), q[1], q[2] - q[3] * .5, s, rx=-math.atan2(f1[0] - f0[0], f1[1] - f0[1]))
        if tw:
            X = s * e; body([(T + .25, -.1, .98, .98), (-1.5, -.15, 1.2, 1.15, 2.8), (1.4, -.2, 1.02, 1.12, 5), (2.3, -.14, .95, 1.02, 8)], None, 16, 4, X); nozzle(X, -.1, T + .3, .5)
            bx(.78, .8, .04, '#0d0e0f', X, -.54, 2.31, ch=0); bx(.88, .06, .5, DARK, X, .3, 2.4, ch=.01); band(-3.1, -.13, 1.1, 1.06, HOT, X, .02)
        else: X = s * w * .5; body([(-1.6, -.1, .4, .6), (.4, -.1, .75, .95, 3), (1.7, -.08, .76, 1.0, 5), (2.5, .02, .68, .9, 7)], None, 14, 3, X); bx(.54, .7, .04, '#0d0e0f', X + s * .03, -.33, 2.52, ch=0)
        Y = Tp[1] * .5 + R[1] * .5; Z = R[2] * .5 + Tp[2] * .5
        pylon(s * Tp[0] * .5, Y - .02, Y - .32, Z - .9); rocket(s * Tp[0] * .5, Y - .45, Z - .7, 2.5, .12); pylon(s * Tp[0] * .72, Y - .02, Y - .24, Z - 1.6, .8); rocket(s * Tp[0] * .72, Y - .34, Z - 1.45, 2.1, .085); rocket(s * Tp[0], Tp[1], Tp[2] - .4, 2.2, .08)
        [bx(.02, .1, .55, '#26282a', s * (w * .505), .12 - i * .16, 1.0, ch=0) for i in range(2)]; seam([(s * w * .3, h * .455, -.8), (s * w * .3, h * .44, -2.2)], .03, (0, 1, 0)); bx(.16, .02, .7, DARK, s * w * .28, h * .44, .2, ch=0)
    if not j['fin'][0][0]: wing(*j['fin'], .24, up=(1, 0, 0), rows=4); [flash(.85, .45, s * .1, 2.2, -3.85, s) for s in two]
    if not tw: nozzle(0, 0, T + .55, .64, .85)
    tank_(0, -h * .5 - .3, .6, 3.6, .27) if army in ('israel', 'ukraine') else None; ball(.05, LAMP, 0, h * .35, T + .9, 6); solid([(q * .02, y, z) for q in two for y, z in ((h * .5, -.4), (h * .5 + .3, -.62), (h * .5 + .3, -.78), (h * .5, -.9))], DARK, bev=0)
    if 'sting' in j: body([(T - 1.3, .1, .2, .2), (T - 1, .1, .38, .38), (T + .8, .1, .55, .55)], None, 12)
    yield from ()


def special():
    if army != 'usa': return
    o = [(0, 6.4), (1.3, 3.4), (6.2, -2.4), (5.7, -3.6), (3.4, -2.6), (1.9, -4.6), (0, -3.5)]; SK, ED = '#4b5259', '#646c73'
    # faceted skins: an upper and a lower fan rising to the middle
    for up in (1, -1):
        rings = [[(x * f, y * up + .02, z * f + dz) for x, z in o + [(-a, b) for a, b in o[-2:0:-1]]] for f, y, dz in ((1, .015, 0), (.9, .16 if up > 0 else .12, 0), (.62, .3 if up > 0 else .2, .1), (.3, .42 if up > 0 else .3, .25), (.001, .44 if up > 0 else .32, .3))]; P = np.array([r + r[:1] for r in rings]); surface(P, np.tile([[0, .02 - up * 4, 0]], (len(P), 1)), SK if up > 0 else ED, GRAIN)
    body([(-3.2, .25, 1.4, .3), (-.8, .34, 2.6, 1.2, 2.6), (2.4, .34, 2, 1.25, 2.4), (4.9, .15, .5, .3)], SK, 18, 4); canopy(2.75, .72, 2.7, .95, .36, (.3, .65))
    for s in two:
        body([(-2.7, .3, 1, .25, 3), (-.6, .4, 1.25, .9, 3), (1.0, .42, 1.05, .74, 5)], '#525a62', 14, 4, s * 1.75); bx(.84, .5, .04, '#0c0d0e', s * 1.75, .17, 1.0, ch=0); bx(1.02, .14, .5, HOT, s * 1.75, .24, -2.6, ch=.01); bx(.9, .08, .03, '#c8743a', s * 1.75, .27, -2.87, ch=0)
        wing((s * 2.1, .2, -1.7, 2), (s * 2.9, 1.6, -3, .9), .16, SK, rows=3); seam([(s * 1.4, .34, 2.2), (s * 5.2, .16, -2.2)], .03, (0, 1, 0)); seam([(s * 2.9, .26, .1), (s * 2.6, .28, -2.4)], .03, (0, 1, 0)); surface([[(s * 3.9, .29, -.6), (s * 3.9, .3, -2.0)], [(s * 4.6, .26, -1.3), (s * 4.6, .26, -2.3)]], [[s * 4.4, -1, -1.5]] * 2, C, 0); bx(.9, .03, 2.4, '#3f4449', s * .55, -.36, .6, ch=0); lights(5.9, .03, -3.0) if s > 0 else None
        seam([(s * .1, -.375, 1.8), (s * .1, -.375, -.6)], .03, (0, -1, 0))
    yield from ()


def rotor(n=5, R=6.3, col='#33373a'):
    turn([(.0, -.12), (.34, -.12), (.38, 0), (.3, .16), (.12, .24), (0, .24)], STEEL, 0, 0, 0, 12, k=0)
    for i in range(n):
        with at(0, 0, 0, i * 2 * pi / n): bx(.16, .1, .9, GUN, 0, -.02, .55, ch=.02); surface([[(a * .23 * (1 if q < .98 else .7), .04 + b * .035 - .16 * ((q * R) / R) ** 2 + .1, q * R) for a, b in ((-1, 0), (-.4, .8), (.5, 1), (1, .1), (.5, -.6), (-.4, -.7), (-1, 0))] for q in (.13, .4, .7, .97, 1)], [(0, .14 - .16 * q * q, q * R) for q in (.13, .4, .7, .97, 1)], col, 0); bx(.44, .05, .32, C, 0, -.04, R * .93, ch=.01); rod((.12, -.08, .3), (.16, .02, 1.0), .025, STEEL, 4)
def tailrotor(x, y, z, r=.95, n=4):
    cyl(.09, .22, STEEL, x - .1, y, z, 'x', 8)
    for i in range(n): a = i * 2 * pi / n + .4; solid([(x + .1 + q * .012, y + math.sin(a) * d + math.cos(a) * u, z + math.cos(a) * d - math.sin(a) * u) for q in two for d in (.1, r) for u in (-.07, .07)], '#33373a', bev=0)
def transport():
    """the USA's supply helicopter, with a crate in the net under it"""
    body([(-3.6, .55, 1.1, 1.1), (-2.6, .15, 2.2, 2.0, 3), (-.6, 0, 2.5, 2.35, 3.6), (1.5, 0, 2.55, 2.35, 3.4), (3.0, -.15, 2.1, 1.85, 2.8), (3.9, -.4, 1.1, 1.0), (4.15, -.45, .5, .5)], None, 20, 4)
    body([(-8.7, 1.0, .35, .5), (-5.6, .85, .6, .75), (-3, .6, 1.15, 1.3)], None, 14, 4); wing((0, .9, -7.4, 1.4), (0, 2.95, -8.5, .8), .22, rows=3); bx(.7, .12, .7, HOT, 0, 1.0, -3.1); body([(-2.6, 1.2, .8, .4), (-1.2, 1.45, 1.5, .85, 3), (.6, 1.5, 1.5, .85, 3), (1.5, 1.3, .9, .4)], None, 16, 3)
    cyl(.16, .8, STEEL, 0, 1.6, 0, 'y', 10); body([(2.35, .42, 2.1, 1.0, 3), (2.5, .4, 2.38, 1.24, 3), (3.0, .27, 2.18, 1.16, 2.8), (3.6, .03, 1.42, .78, 2.5), (3.75, -.04, .9, .4)], GLASS, 20, 4, k=0); [rod((x, .99, 2.62), (x * .8, .42, 3.62), .035, DARK, 5) for x in (-.42, 0, .42)]
    tailrotor(.28, 2.4, -8.6)
    for s in two:
        body([(-2.3, 1.32, .5, .5), (-.9, 1.35, .72, .68), (.7, 1.35, .7, .66), (.95, 1.35, .56, .54)], None, 12, 3, s * .85); cyl(.22, .04, '#0d0e0f', s * .85, 1.35, .95, 'z', 12); cyl(.2, .35, HOT, s * .85, 1.32, -2.55, 'z', 10)
        wing((s * .1, 1, -7, .9), (s * 1.6, 1.02, -7.3, .6), .12, rows=3); bx(.03, .95, 1.5, DARK, s * 1.255, -.75, -.2, ch=0); bx(.04, .75, .55, GLASS, s * 1.265, -.32, .1, k=0, ch=0); bx(.04, .75, .5, GLASS, s * 1.26, -.32, -.6, k=0, ch=0); bx(.04, .7, .7, GLASS, s * 1.2, -.2, 2.0, k=0, ch=0); flash(1.4, .38, s * 1.26, .55, -1.6, s)
        rod((s * .9, -.95, 1.7), (s * 1.3, -1.6, 1.8), .06, STEEL, 6); rod((s * .8, -.9, -1.2), (s * 1.3, -1.6, -1.2), .06, STEEL, 6)
        for z in (1.8, -1.2): cyl(.27, .18, TYRE, s * 1.3 - .09, -1.62, z, 'x', 14); cyl(.12, .2, STEEL, s * 1.3 - .1, -1.62, z, 'x', 8)
        [bx(.02, .5, .02, DARK, s * 1.262, -.7, z, ch=0) for z in (.62, -1.02)]
    crate(1.5, 0, -2.75, .1) ; [rod((q * .7, -1.35, .1 + p * .7), (0, -.95, .1), .02, STEEL, 4) for q in two for p in two]; ball(.06, RED, 0, 1.4, -5, 6); aerial(.3, 1.15, -4, .6)
    yield (0, 2.45, 0)
    rotor(4, 6.3)
def helicopter():
    if army == 'iran': return
    st = dict(usa=0, china=1, russia=2, israel=3, ukraine=2)[army]
    # a narrow two-seat gunship: stepped cockpits, stub wings, chin gun
    body([(-3.6, .5, .9, .95), (-2.2, .25, 1.45, 1.6, 3), (-.4, .05, 1.6, 1.95, 3.2), (1.4, -.1, 1.45, 1.75, 3), (2.9, -.35, 1.15, 1.25, 2.8), (4.1, -.55, .75, .75), (4.45, -.6, .4, .42)] if st != 2 else [(-3.6, .5, 1.0, 1.05), (-2.2, .2, 1.9, 1.9, 3), (-.4, 0, 2.1, 2.2, 3.2), (1.3, -.1, 1.9, 2.0, 3), (2.9, -.4, 1.2, 1.2, 2.6), (4.1, -.65, .8, .7), (4.45, -.68, .4, .4)], None, 18, 4)
    body([(-8.7, 1.05, .3, .42), (-5.8, .9, .5, .62), (-3, .55, 1.0, 1.1)], None, 14, 4); wing((0, .85, -7.3, 1.5), (0, 2.95, -8.6, .75), .22, rows=3); tailrotor(.26, 2.35, -8.55, .95, 4 if st != 2 else 3)
    if st == 2:
        for z, y, r in ((3.15, .28, .5), (1.95, .82, .6)): ball(r, GLASS, 0, y, z, 16, .95); body([(z - .03, y, r * 2.03, r * 1.95), (z + .03, y, r * 2.03, r * 1.95)], DARK, 16, 1)
    else:
        for z, y in ((3.0, .1), (1.75, .62)): solid([(q * a, y + b, z + c) for q in two for a, b, c in ((.5, 0, .75), (.6, 0, -.6), (.36, .72, -.5), (.34, .72, .02))], GLASS, k=0, bev=.02); [rod((q * .5, y + .01, z + .76), (q * .35, y + .74, z + .02), .028, DARK, 4) for q in two]; [rod((q * .35, y + .74, z + .02), (q * .37, y + .74, z - .5), .028, DARK, 4) for q in two]; rod((-.35, y + .74, z + .02), (.35, y + .74, z + .02), .028, DARK, 4)
    body([(-2.9, .95, .7, .5), (-1.4, 1.3, 1.05, .95, 3), (.4, 1.35, 1.0, .85, 3), (1.1, 1.2, .6, .4)], None, 14, 3); cyl(.15, .85, STEEL, 0, 1.55, 0, 'y', 10)
    for s in two:
        X = .95 if st != 2 else 1.0; body([(-2.2, 1.0, .5, .5), (-.9, 1.02, .8, .78), (.6, 1.02, .76, .74), (.85, 1.02, .6, .58)], None, 12, 3, s * X); cyl(.24, .04, '#0d0e0f', s * X, 1.02, .85, 'z', 12); cyl(.22, .4, HOT, s * X, 1.0, -2.5, 'z', 10, r2=.26)
        wing((s * .6, -.1, .75, 1.35), (s * 2.55, -.28 if st != 2 else -.42, .45, .9), .2, rows=3); wing((s * .1, .95, -6.3, .8), (s * 1.5, .97, -6.6, .55), .11, rows=2)
        # rocket pod inboard, guided missiles outboard
        pylon(s * 1.35, -.15, -.42, .15, .7); cyl(.24, 1.5, '#4c5040', s * 1.35, -.68, -.6, 'z', 14); [cyl(.045, .02, '#0d0e0f', s * 1.35 + .13 * math.cos(a), -.68 + .13 * math.sin(a), .9, 'z', 6, c=.004) for a in np.arange(6) * pi / 3]; cyl(.05, .02, '#0d0e0f', s * 1.35, -.68, .9, 'z', 6, c=.004)
        pylon(s * 2.1, -.22, -.42, .1, .7); [rocket(s * 2.1 + q * .16, -.55 - p * .3, .1, 1.6, .075, '#5d6148') for q in two for p in (0, 1)]; rocket(s * 2.6, -.3, .1, 1.5, .06)
        flash(1.1, .32, s * (.8 if st != 2 else 1.04), .3, -1.0, s); bx(.03, .5, .7, DARK, s * (.8 if st != 2 else 1.03), -.6, -.6, ch=0)
        rod((s * .55, -.8, .9), (s * 1.05, -1.75, 1.15), .07, STEEL, 6); rod((s * .5, -.5, 1.5), (s * 1.0, -1.7, 1.15), .04, STEEL, 5); cyl(.3, .2, TYRE, s * 1.12 - .1, -1.78, 1.15, 'x', 14); cyl(.13, .22, STEEL, s * 1.12 - .11, -1.78, 1.15, 'x', 8)
    rod((0, .75, -7.4), (0, -.1, -7.8), .05, STEEL, 5); cyl(.18, .12, TYRE, -.06, -.15, -7.85, 'x', 12)
    turn([(.0, 0), (.22, 0), (.26, .06), (.26, .26), (.2, .3), (0, .3)], DARK, 0, -1.2, 3.0, 12, k=0); cyl(.045, 1.15, GUN, 0, -1.08, 3.1, 'z', 8); cyl(.07, .3, GUN, 0, -1.08, 3.15, 'z', 8); ball(.23, DARK, 0, -.78, 4.25, 12); [cyl(.07, .02, '#54809a', q * .09, -.78, 4.46, 'z', 8, c=.004) for q in two]
    ball(.05, RED, 0, 1.25, -4.6, 6); aerial(.2, 1.1, -3.6, .55)
    yield (0, 2.42, 0)
    if st == 0: turn([(0, .24), (.34, .26), (.42, .4), (.34, .56), (0, .6)], DARK, n=14, k=0)
    rotor({0: 4, 1: 5, 2: 5, 3: 4}[st], 6.3)


def prop(z, r, n=2, y=0, x=0, s=1, a0=.5):
    turn([(.13, 0), (.12, .14), (.05, .28), (0, .3)], STEEL, x, y, z, 10, rx=pi / 2 * s, k=0)
    for i in range(n): a = a0 + i * 2 * pi / n; surface([[(x + math.cos(a) * d - math.sin(a) * u * q, y + math.sin(a) * d + math.cos(a) * u * q, z + s * .08 + e * u * 6) for u, e in ((-.075, .04), (0, .06), (.075, -.04), (0, -.06), (-.075, .04))] for d, q in ((.08, .6), (r * .45, 1.2), (r * .9, .9), (r, .3))], [(x + math.cos(a) * d, y + math.sin(a) * d, z + s * .08) for d in (.08, r * .45, r * .9, r)], '#2b2d2e', 0)
def eye(y, z, r=.2): turn([(0, 0), (r * .9, 0), (r, .05), (r, .12)], DARK, 0, y + r * .6, z, 10, k=0); ball(r, '#3c4142', 0, y, z, 12); cyl(r * .5, .03, '#54809a', 0, y - .02, z + r * .88, 'z', 9, c=.005)
def arrow(k=1., jet_=False):
    """delta-winged one-way drone"""
    q = lambda *a: [x * k for x in a]
    body([(-1.95 * k, 0, .5 * k, .46 * k), (-1.2 * k, 0, .58 * k, .56 * k), (.6 * k, 0, .6 * k, .6 * k), (1.6 * k, 0, .42 * k, .42 * k), (2.15 * k, 0, .16 * k, .16 * k), (2.3 * k, 0, .03, .03)], None, 16, 4)
    for s in two:
        wing((s * .15 * k, 0, 1.4 * k, 2.9 * k), (s * 1.9 * k, 0, -1.2 * k, .75 * k), .22 * k, rows=4); stripe((s * .15 * k, 0, 1.4 * k, 2.9 * k), (s * 1.9 * k, 0, -1.2 * k, .75 * k), .6, .78, .22 * k); wing((s * 1.9 * k, -.45 * k, -1.25 * k, .7 * k), (s * 1.9 * k, .5 * k, -1.4 * k, .5 * k), .07 * k, rows=2); flash(.4 * k, .26 * k, s * 1.95 * k, .16 * k, -1.62 * k, s)
    band(1.0 * k, 0, .54 * k, .54 * k); band(-.4 * k, 0, .6 * k, .6 * k); [bx(.16 * k, .012, .3 * k, DARK, s * .12 * k, .29 * k, .3 * k, ch=0) for s in two]
def drone():
    if army == 'iran':
        arrow(); bx(.34, .26, .6, GUN, 0, .22, -1.4); [cyl(.09, .3, STEEL, s * .17 - (.3 if s < 0 else 0), .36, -1.35, 'x', 8) for s in two]; [cyl(.1, .02, DARK, s * (.22 + i * .07), .36, -1.35, 'x', 8, c=.003) for s in two for i in range(3)]; prop(-1.98, .72, 2, s=-1); wing((0, .22, .2, 1.2), (0, .5, -.5, .6), .1, rows=2)
    elif army == 'usa':
        body([(-2.25, 0, .3, .3), (-1.6, 0, .42, .42), (.8, 0, .5, .5), (1.8, .12, .7, .68), (2.4, .07, .5, .46), (2.6, .03, .2, .2)], None, 16, 4); prop(-2.27, .66, 3, s=-1); eye(-.36, 1.7, .19); band(.4, 0, .5, .5); bx(.2, .1, .4, DARK, 0, .24, -1.3); aerial(.1, .3, .6, .35)
        for s in two: wing((s * .2, .15, .6, .85), (s * 4, .3, .3, .4), .13, rows=4); stripe((s * .2, .15, .6, .85), (s * 4, .3, .3, .4), .74, .87, .13); wing((s * .1, .1, -1.6, .7), (s * .95, .85, -2, .4), .08, rows=2); pylon(s * 1.3, .15, -.02, .2, .5); rocket(s * 1.3, -.12, .2, 1.2, .07, '#5d6148')
    elif army == 'china':
        body([(-1.05, 0, .42, .42), (-.4, .04, .62, .66), (.5, .05, .7, .75), (1.6, 0, .5, .52), (2.0, -.04, .22, .24), (2.12, -.05, .05, .05)], None, 16, 4); prop(-1.07, .62, 3, s=-1); eye(-.4, 1.15, .18); bx(1.6, .05, .42, None, 0, .94, -2.42); band(.2, .05, .69, .73)
        for s in two: wing((s * .25, .2, .5, 1), (s * 3.2, .2, .2, .6), .15, rows=4); stripe((s * .25, .2, .5, 1), (s * 3.2, .2, .2, .6), .7, .85, .15); body([(-2.5, .15, .1, .1), (-.4, .15, .17, .17), (.45, .15, .14, .14), (.6, .15, .03, .03)], None, 9, 3, s * .95); wing((s * .95, .15, -1.9, .7), (s * .78, .95, -2.2, .45), .07, rows=2); flash(.36, .24, s * .88, .62, -2.32, s); pylon(s * 1.6, .18, .0, .0, .4); rocket(s * 1.6, -.08, .0, 1.1, .065)
    elif army == 'russia':
        body([(-1.85, 0, .22, .24), (-.8, 0, .42, .44), (.3, 0, .55, .56, 2.8), (1.5, 0, .5, .5), (2.0, 0, .28, .28)], None, 16, 4); prop(1.98, .62, 2); eye(-.4, 1.1, .19); bx(.32, .24, .55, DARK, 0, .24, 0); band(-.3, 0, .49, .5); aerial(0, .4, -.4, .4); cyl(.035, .5, GUN, .2, .2, 1.0, 'z', 6)
        for s in two:
            wing((s * .2, .2, .7, 1), (s * 2.7, .35, -.5, .6), .15, rows=4); stripe((s * .2, .2, .7, 1), (s * 2.7, .35, -.5, .6), .68, .85, .15); [wing((s * .1, q * .05, -1.1, .6), (s * .9, q * .6, -1.6, .4), .07, rows=2) for q in two]
    elif army == 'israel':
        body([(-1.95, 0, .36, .36, 3), (-1.55, 0, .55, .55, 4), (1.8, 0, .55, .55, 4), (2.0, 0, .46, .46, 3)], None, 16, 4); ball(.24, GLASS, 0, 0, 2.05, 14); turn([(.27, 0), (.27, .06), (.22, .08)], DARK, 0, 0, 1.96, 14, rx=pi / 2, k=0); prop(-1.97, .6, 2, s=-1); [band(z, 0, .555, .555, e=4) for z in (1.0, -.2)]; band(.55, 0, .56, .56, '#b99a32', e=4)
        for s in two: wing((s * .2, .16, 1.3, .7), (s * 2, .16, 1.1, .6), .1, rows=3); stripe((s * .2, .16, 1.3, .7), (s * 2, .16, 1.1, .6), .62, .84, .1); wing((s * .2, .16, -.9, .7), (s * 2, .16, -1.1, .6), .1, rows=3); wing((s * 1.95, .16, -1.1, .6), (s * 1.95, .75, -1.25, .45), .06, C, rows=2); wing((s * .1, -.2, -1.0, .5), (s * .5, -.6, -1.3, .35), .06, rows=2)
    else: # quadcopter with a shaped charge
        solid([(q * x, y, z) for q in two for y, f in ((-.06, 1), (.1, .85)) for x, z in ((.25 * f, .9), (.42 * f, .5), (.42 * f, -.8))], '#3b4042', bev=.02); bx(.46, .24, .9, C, 0, .12, -.15, ch=.04); bx(.5, .05, .06, DARK, 0, .3, .05, ch=0); bx(.5, .05, .06, DARK, 0, .3, -.4, ch=0); bx(.3, .16, .2, DARK, 0, .1, .66); cyl(.08, .06, '#54809a', 0, .18, .76, 'z', 9)
        body([(-.75, -.32, .3, .3), (.5, -.32, .36, .36), (.72, -.32, .32, .32)], '#59603f', 12, 2); turn([(.16, 0), (.05, .4), (.03, .62), (0, .63)], '#8a6d3a', 0, -.32, .72, 12, rx=pi / 2, k=0); [bx(.4, .03, .08, '#222222', 0, -.14, z, ch=0) for z in (-.4, .3)]; rod((.2, .15, -.75), (.35, .85, -.95), .022, GUN, 5); [cable([(q * .1, .1, .6), (q * .22, 0, .75), (q * .1, -.2, .8)]) for q in two]
        for s in two:
            for t in two:
                a, b = s * 1.15, t * 1.15; rod((s * .2, .02, t * .4), (a, .04, b), .06, '#26292b', 6); turn([(.0, 0), (.17, 0), (.18, .05), (.16, .26), (.08, .3), (0, .3)], STEEL, a, -.04, b, 12, k=0); turn([(.175, 0), (.175, .04)], '#b5622e', a, .1, b, 12, k=0); rod((s * .75, -.02, t * .85), (s * .8, -.42, t * .9), .025, GUN, 4)
                with at(a, .28, b, .6 * s * t): surface([[(d, e * .02 + .02, f * w) for f, e in ((-1, 0), (0, 1), (1, .3), (0, -1), (-1, 0))] for d, w in ((-.78, .03), (-.5, .08), (0, .05), (.5, .08), (.78, .03))], [(d, .02, 0) for d in (-.78, -.5, 0, .5, .78)], '#7d8588', 0)
    yield from ()
def hunter():
    if army != 'iran': return
    # long-winged armed drone
    body([(-3.6, .05, .45, .45), (-2.4, .05, .78, .78), (.8, 0, .82, .84), (2.8, .16, 1.08, 1.06), (3.8, .1, .86, .8), (4.25, .02, .4, .38), (4.35, 0, .05, .05)], None, 18, 4); prop(-3.62, 1.05, 3, .05, s=-1); eye(-.6, 2.6, .3); [band(z, .02, q, q) for z, q in ((1.4, .87), (-.9, .81))]; bx(.36, .2, .9, DARK, 0, .4, -2.4); bx(.24, .02, .7, DARK, 0, .43, .2, ch=0); aerial(.12, .5, 1.0, .5)
    for s in two:
        a, b = (s * .35, .22, 1.0, 1.35), (s * 6.4, .48, .45, .62); wing(a, b, .22, rows=5); stripe(a, b, .74, .86, .22); wing((s * .2, .15, -2.4, 1.15), (s * 1.6, 1.38, -3.1, .65), .12, rows=3); wing((s * .2, -.1, -2.6, .8), (s * .75, -.7, -3.0, .45), .09, rows=2); flash(.42, .3, s * 1.36, 1.05, -3.3, s, rx=-.85); lights(6.4, .48, .2) if s > 0 else None
        for x, l in ((1.7, 1.9), (2.7, 1.6)): y = .22 + .26 * (x - .35) / 6; pylon(s * x, y - .02, y - .3, .35, .75); rocket(s * x, y - .44, .4, l, .11, '#cfcfc6')
        bx(.02, .22, .5, DARK, s * .41, .05, -1.6, ch=0); [rod((s * .3, -.35, z), (s * .8, -.95, z), .035, STEEL, 5) for z in (.2,)]; cyl(.14, .1, TYRE, s * .82 - .05, -.98, .2, 'x', 10)
    yield from ()
def heavydrone():
    if army != 'iran': return
    # the big delta: jet engine on its back, twin fins
    k = 1.6; body([(-2.9, 0, .7, .66), (-1.9, 0, .98, .92), (1.0, 0, .98, .98), (2.6, 0, .7, .7), (3.45, 0, .26, .26), (3.68, 0, .03, .03)], None, 18, 4); [band(z, 0, q, q) for z, q in ((1.7, .9), (-.7, .985))]
    for s in two:
        a, b = (s * .25, 0, 2.3, 4.8), (s * 3.05, 0, -2.0, 1.2); wing(a, b, .34, rows=5); stripe(a, b, .58, .76, .34); wing((s * 3.08, -.55, -1.95, 1.15), (s * 3.08, .75, -2.35, .75), .1, rows=3); flash(.55, .34, s * 3.14, .32, -2.65, s); [bx(.22, .015, .42, DARK, s * .2, .47, z, ch=0) for z in (.3, 1.0)]; bolts([(s * .3, .47, z) for z in (.7, -.1, 1.35)], 'y')
    body([(-3.0, .62, .5, .5), (-2.2, .66, .72, .7), (-1.0, .66, .7, .68), (-.5, .64, .58, .56)], '#7d8078', 16, 3); cyl(.23, .04, '#0d0e0f', 0, .64, -.49, 'z', 14); nozzle(0, .62, -2.95, .27, .4, 10); solid([(q * .05, y, z) for q in two for y, z in ((.3, -.8), (.3, -2.3), (.45, -.9), (.45, -2.2))], DARK, bev=0); rod((0, 0, 3.6), (0, 0, 4.0), .015, STEEL, 4)
    yield from ()


def harvester():
    if army == 'usa': yield from transport(); return
    if army != 'ukraine': return
    solid([(q * x * f, y, z * f) for q in two for y, f in ((0, 1), (.45, .8)) for x, z in ((.5, 1), (.9, .4), (.9, -.4), (.5, -1))], None, bev=.05); bx(.62, .1, .9, C, 0, .45, 0, ch=.02); [bx(.66, .13, .06, DARK, 0, .44, z, ch=0) for z in (-.3, .3)]; bx(.3, .14, .2, DARK, 0, .18, .98); cyl(.08, .05, '#54809a', 0, .25, 1.07, 'z', 9); aerial(.4, .4, -.6, .7); grille(.7, .3, 0, .42, -.62, 4)
    for i in range(6):
        t = (i + .5) * pi / 3; X, Z = math.cos(t) * 2.1, math.sin(t) * 2.1; rod((X * .35, .22, Z * .35), (X, .32, Z), .085, '#26292b', 7); cyl(.12, .12, STEEL, X * .5, .19, Z * .5, 'y', 8); turn([(0, 0), (.2, 0), (.21, .06), (.19, .3), (.1, .36), (0, .36)], STEEL, X, .24, Z, 12, k=0); turn([(.212, 0), (.212, .05)], C, X, .36, Z, 12, k=0); ball(.045, RED if i % 2 else '#3fae5a', X * 1.1, .28, Z * 1.1, 6)
        for q in (0, 1):
            with at(X, .62 + q * .0, Z, i * .7 + q * pi / 2): surface([[(d, e * .02, f * w) for f, e in ((-1, 0), (0, 1), (1, .3), (0, -1), (-1, 0))] for d, w in ((-.85, .03), (-.5, .1), (0, .06), (.5, .1), (.85, .03))], [(d, 0, 0) for d in (-.85, -.5, 0, .5, .85)], '#3b3f42', 0)
    crate(1.15, 0, -1.12, 0) ; [rod((q * .5, .05, p * .5), (q * .5, -.1, p * .5), .03, STEEL, 4) for q in two for p in two]
    for s in two: pipe([(s * .7, .0, .8), (s * .95, -1.0, .9), (s * .95, -1.0, -.9), (s * .7, .0, -.8)], .045, '#2a2d2e', 6)
    yield from ()


def supply():
    """a loaded pallet, standing on the ground, 2.2 x 1.5 x 2 m"""
    for i in range(3): bx(.12, .1, 2.0, '#7a5b36', -.95 + i * .95, 0, 0, k=WOOD, ch=.01)
    for i in range(7): bx(2.2, .035, .24, '#8d6b41', 0, .1, -.87 + i * .29, k=WOOD, ch=.005)
    def case(w, h, d, x, y, z, col, ry=0):
        with at(x, y, z, ry):
            bx(w, h, d, col, 0, 0, 0, ch=.02); [bx(w + .03, .07, d + .03, '#5d5232', 0, q, 0, ch=.008) for q in (.03, h - .1)]; [bx(.07, h, .035, '#5d5232', q * w * .36, 0, p * d / 2, ch=.005) for q in two for p in two]; [bx(.04, .07, .22, STEEL, q * (w / 2 + .015), h * .5, 0, ch=.005) for q in two]; bx(w * .34, h * .3, .012, '#d8d2b8', 0, h * .36, d / 2 + .004, ch=0)
    case(1.0, .62, .9, -.54, .14, .5, '#7b7346'); case(1.0, .62, .9, .54, .14, .5, '#6d6a42'); case(1.0, .62, .9, -.54, .14, -.48, '#66633c'); case(1.0, .62, .9, .54, .14, -.48, '#7b7346', .02)
    case(.95, .55, .85, -.5, .78, -.42, '#83794c', .05); case(.8, .42, .7, .5, .78, .45, '#5f6142', -.08); [drum(.27, .66, c, x, .78, z, 14, c=.03) for c, x, z in (('#6b3b2b', .3, -.62), ('#55603f', .8, -.5))]; [pack(-.62 + i * .1, .78 + i * .22, .5, .8 - i * .12, .22, .55, '#a3915f', .1 * i) for i in range(3)]
    for z in (-.55, .52): [rod((s * 1.09, .12, z), (s * 1.09, .77, z), .014, '#c9b04a', 4) for s in two]
    bx(.5, .015, .5, '#e9e4d2', -.5, 1.335, -.42, ry=.05, ch=0); bx(.34, .02, .1, C, -.5, 1.336, -.42, ry=.05, ch=0); bx(.1, .02, .34, C, -.5, 1.336, -.42, ry=.05, ch=0); roll(.52, 1.33, .42, .75, .1)


def centre():
    """flying models are centred on y and z, like the simple ones"""
    a = np.concatenate([p[0] for p in parts]); c = (a.min(0) + a.max(0)) / 2; c[0] = 0
    for i, p in enumerate(parts): parts[i] = (p[0] - c, *p[1:])
    return c
def main():
    studio(); 'Cube' in bpy.data.objects and bpy.data.objects.remove(bpy.data.objects['Cube']); v.pictures(); shots = []; global C
    KIND = dict(aircraft=aircraft, special=special, helicopter=helicopter, drone=drone, hunter=hunter, heavydrone=heavydrone, harvester=harvester, supply=supply)
    for t in only or list(KIND):
        if t == 'supply' and army != 'iran': continue
        parts.clear(); v.rnd = v.blocks.rnd = np.random.default_rng(len(t) * 7 + 3); globals()['rnd'] = v.rnd; t0 = time.time(); g = KIND[t](); piv = next(g, None) if g else None
        if not parts: continue
        name = 'shared-supply' if t == 'supply' else f'{army}-{t}'
        if t == 'supply': o = [finish(out, name, '#b1976a', 40, 1.2, .4)]
        else: c = centre(); a = np.concatenate([p[0] for p in parts]); print('GAME', name, 'size', np.ptp(a, axis=0).round(2), 'moved', c.round(2), flush=True); o = [finish(out, name, None, 32, 1.4, -9)]
        if piv: piv = np.array(piv) - c; print('GAME', name, 'pivot', piv.round(3).tolist(), flush=True); parts.clear(); next(g, None); q = finish(out, name + '-gun', None, 24, 1., -9); q.location = (piv[0], -piv[2], piv[1]); o.append(q)
        big = max(max(q.dimensions) for q in o) / 7.5; up = 0 if t == 'supply' else 3.
        for q in o: q.location.z += up
        for i, (eye, look) in enumerate((((6.5, 6.8, 8.5), (0, 0, 0)), ((-7, 5., -8.5), (0, 0, 0)))): w = lambda p: (p[0] * big, p[1] * big + up, p[2] * big); shot(f'{out}/{t}{i}.png', w(eye), w(look), 44, 1000, 720, 32); shots.append(f'{out}/{t}{i}.png')
        [bpy.data.objects.remove(q) for q in o]; print('STEP', army, t, round(time.time() - t0), flush=True)
    if shots: im = [Image.open(s).convert('RGB') for s in shots]; W_ = Image.new('RGB', (2000, 720 * ((len(im) + 1) // 2))); [W_.paste(q, (1000 * (j % 2), 720 * (j // 2))) for j, q in enumerate(im)]; W_.save(f'{out}/sheet-{army}.jpg', quality=88)
    sys.stdout.flush(); os._exit(0)
if __name__ == '__main__': main()
