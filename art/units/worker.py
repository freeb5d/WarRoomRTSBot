"""Iran's builder, sculpted from distance fields. 1 unit = 10 cm, x = his left, y = forward, z = up, feet on z = 0.
python art/units/worker.py out  ->  pictures and iran-dozer.bin, the light model for the game."""
import sys, os, math, time
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'commanders'))
import numpy as np, bpy
from mathutils import Vector
from kit import *
from gear import cloth, smax, picture
from people import crop
out = sys.argv[1]; os.makedirs(out, exist_ok=True); T0 = time.time()
bpy.ops.wm.read_factory_settings(use_empty=True); S = bpy.context.scene
A = lambda *v: np.array(v, np.float32)
def say(t): print('STEP', t, round(time.time() - T0, 1), flush=True)

# ---------- skeleton ----------
HIP = (A(.92, 0, 9.0), A(-.92, 0, 9.0)); KNEE = (A(1.12, .95, 5.2), A(-1.15, .30, 5.15)); ANK = (A(1.22, .85, 1.2), A(-1.35, -1.25, 1.2))
SHR, ELR, HAR = A(-1.95, -.05, 14.0), A(-2.75, .75, 11.75), A(-1.95, 2.15, 12.75)
SHL, ELL_, HAL = A(1.95, -.05, 14.0), A(2.65, -.35, 11.3), A(2.80, .35, 8.75)
WRR = HAR + (ELR - HAR) * .28; WRL = HAL + (ELL_ - HAL) * .28
HD = A(0, .42, 16.45); HS = 1.13
h0, h1 = A(-1.93, 3.1, 11.75), A(-1.80, -2.75, 17.15)   # hammer handle, from the hand over the shoulder

# ---------- body fields ----------
def torso(p):
    d = ell(p, (0, -.02, 12.75), (1.78, 1.12, 2.15)); d = su(d, ell(p, (0, .08, 10.6), (1.52, 1.10, 1.7)), .5)
    d = su(d, cap(mirror(p), (.35, -.1, 14.75), (1.85, -.08, 14.05), .50, .62), .4); return su(d, cap(p, (0, .0, 14.4), (0, .15, 15.3), .62, .56), .3)
def crumple(p, k=1., s=0, f=1.15):
    q = p * A(1.1, 1, .62); return k * (.085 * (1 - np.abs(wob(q, f, s))) ** 3 + .035 * wob(p, 2.7, s + 1) + .012 * wob(p, 6, s + 2))
def sleeve(p, a, b):
    t = np.clip(((p - a) @ (b - a)) / ((b - a) @ (b - a)), 0, 1); d = cap(p, a, b, .62, .53)
    return d - .05 * np.sin(t * 17 + 1.5 * np.arctan2(p[:, 1] - a[1], p[:, 0] - a[0])) * t
def upto(a, b, t): return a + (b - a) * t
cutR, cutL = upto(SHR, ELR, .70), upto(SHL, ELL_, .70)
def shirt(p):
    d = torso(p) - .05; d = su(d, sleeve(p, SHR, cutR), .22); d = su(d, sleeve(p, SHL, cutL), .22)
    return smax(d + .03 - crumple(p, 1.35, 3, .95), 9.2 - p[:, 2], .05)
def cuff(a, b):
    c = upto(a, b, .70); n = (b - a) / np.linalg.norm(b - a)
    def f(p):
        q = p - c; h = q @ n; r = np.sqrt(np.maximum((q * q).sum(1) - h * h, 0)); return smax(np.abs(r - .57 - .03 * np.sin(4 * h + 9 * r)) - .075, np.abs(h + .10 * wob(p, 1.6)) - .30, .06) - .015 * np.sin(24 * h)
    return f
def arm(e, w, s):
    m = upto(e, w, .28); return lambda p: su(su(np.minimum(cap(p, e, w, .40, .285), cap(p, upto(s, e, .55), e, .45, .40)), ell(p, m, (.45, .45, .70)), .16), ell(p, w, (.30, .30, .34)), .15) + .008 * wob(p, 5)
def leg(i):
    h, k, a = HIP[i], KNEE[i], ANK[i]
    def f(p):
        d = su(cap(p, h, k, .98, .70), cap(p, k, a, .68, .60), .22)
        z = p[:, 2]; stack = smooth(2.9, 1.5, z) * .085 * np.sin(z * 8.5 + 1.3 * np.arctan2(p[:, 1] - a[1], p[:, 0] - a[0]) + i) ; bend = np.exp(-((z - k[2] - .1) / .75) ** 2) * .06 * np.sin(z * 9 + p[:, 0] * 2)
        return d - stack - bend
    return f
L0, L1 = leg(0), leg(1)
def trousers(p):
    d = su(ell(p, (0, -.05, 9.35), (1.56, 1.16, 1.35)), np.minimum(L0(p), L1(p)), .35); d = d - crumple(p, 1., 7, .95)
    return smax(smax(d, p[:, 2] - 9.75, .05), 1.35 + .05 * wob(p, 2) - p[:, 2], .05)
VT = lambda p: torso(p) - .20 - .035 * wob(p * A(1, 1, .5), 1.1, 5) - .012 * wob(p, 3.5, 2)
def vestcut(p):
    a = np.abs(p[:, 0]); y, z = p[:, 1], p[:, 2]
    side = a - np.interp(z, [9, 11.4, 12.3, 13.2, 14.2, 15.2], [9, 2.6, 1.72, 1.50, 1.52, 1.50])
    neck = np.where(y > .25, (z - 12.35) * .42 - a, np.hypot(a, y + .05) * -1 + .80 + (z < 14.2) * -9)
    return np.maximum(np.maximum(side, neck), np.maximum(9.35 + .05 * np.sin(a * 5) - z, np.where(y > .3, .035 - a, -9)))
def vest(p): return smax(np.maximum(VT(p), -(VT(p) + .16)), vestcut(p), .05)
def stripe(th, w): # reflective tape: two rings and two braces
    def f(p):
        a, z = np.abs(p[:, 0]), p[:, 2]; r = np.minimum(np.abs(z - 10.15), np.abs(z - 11.35)); r = np.minimum(r, np.maximum(np.abs(a - 1.13 + .012 * (z - 11) ), 11.3 - z)) - w
        return smax(np.maximum(VT(p) - th, -(VT(p) + .02)), np.maximum(r, vestcut(p) + .03), .015)
    return f

# ---------- small makers ----------
def put(name, f, lo, hi, vox, mat, color=None, parent=None): o = sculpt(name, f, lo, hi, vox, mat, parent, color); return o
def around(f, pts, pad_, *a, **k):
    P = np.array(pts); return f, P.min(0) - pad_, P.max(0) + pad_
def local(origin, X, Y): # frame with X and Y axes, Z completes it
    X = np.array(X, np.float32); X /= np.linalg.norm(X); Y = np.array(Y, np.float32); Y = Y - (Y @ X) * X; Y /= np.linalg.norm(Y); R = np.stack([X, Y, np.cross(X, Y)], 1).astype(np.float32)
    return lambda p: (p - np.asarray(origin, np.float32)) @ R
def dusty(hexc, top=3.2, k=.55, var=.10, seed=0, dust='#b59b6e'):
    b = lin(hexc); d = lin(dust)
    def f(v):
        m = k * smooth(top, .2, v[:, 2] + .5 * wob(v, 1.3, seed)) + .16 * smooth(.25, .9, wob(v, .8, seed + 4)); m = np.clip(m, 0, 1)[:, None]
        return np.clip(b * (1 + var * wob(v, 1.7, seed) + .05 * wob(v, 7, seed))[:, None] * (1 - m) + d * m, 0, 1)
    return f
def fist(name, grip, axis, wrist, mat, col, r=.20, s=1.):
    """a gloved hand closed round a bar: grip = point on the bar, axis = its direction"""
    ax = np.array(axis, np.float32); ax /= np.linalg.norm(ax); u = np.asarray(wrist) - grip; u = u - (u @ ax) * ax; u /= np.linalg.norm(u); v = np.cross(ax, u)
    P = lambda t, a, R: grip + ax * t + (u * np.cos(a) + v * np.sin(a)) * R
    fr = .155 * s; R = r + fr * .92; ch = []
    for i, t in enumerate((-.44, -.145, .15, .43)):
        q = np.linspace(.15, 4.1 - .15 * abs(i - 1), 9); ch.append((np.array([P(t * s + .02 * k, a, R + (.05 if k in (3, 6) else 0)) for k, a in enumerate(q)]), np.linspace(fr * 1.08, fr * .88, 9)))
    th = np.linspace(-.3, -2.9, 6); thumb = (np.array([P(.52 * s - .05 * k, a, R + .03) for k, a in enumerate(th)]), np.linspace(fr * 1.25, fr * .95, 6))
    pc = grip + u * (r + .26 * s) + v * .04; w = np.asarray(wrist)
    def f(p):
        q = local(pc, ax, u)(p); d = su(box(q, (0, 0, 0), (.56 * s, .17 * s, .30 * s), .15), cap(p, pc, w, .33 * s, .36 * s), .2)
        for pts, rs in ch: d = su(d, poly(p, pts, rs), .035)
        d = su(d, poly(p, *thumb), .09); return ss(d, cap(p, grip - ax * 2, grip + ax * 2, r - .01), .02) - .008 * wob(p, 7)
    cd = (np.asarray(wrist) - pc); cd /= np.linalg.norm(cd); ce = w + cd * .42
    g = lambda p: su(f(p), cap(p, w, ce, .37, .47) - .02 * np.sin(20 * ((p - w) @ cd)), .08)
    put(name, g, np.minimum(np.minimum(grip, ce), pc) - 1.05, np.maximum(np.maximum(grip, ce), pc) + 1.05, .021, mat, col)

# ---------- materials ----------
skin = material('skin', vcol=True, rough=.5, sss=.22, bump=(60, .0025), spec=.35)
mshirt = cloth('shirtcloth', None, vcol=True, bump=(9, .02)); mden = cloth('denim', None, .9, (11, .03), vcol=True); mvest = cloth('vestcloth', None, .7, (12, .012), vcol=True)
leather = material('hide', vcol=True, rough=.62, bump=(9, .02), spec=.4); glove = material('gloves', vcol=True, rough=.8, bump=(10, .02), spec=.3)
steel = material('steel', '#8d9499', .32, metal=1, bump=(5, .012)); dark = material('rubber', '#1b1b1a', .7, spec=.4); wood = material('wood', vcol=True, rough=.5, spec=.45, coat=.15)
tape = material('tape', '#dfe3e2', .28, metal=.35, spec=.8, bump=(30, .004)); lime = material('lime', '#d8e23a', .6, emit=.12); brass = material('brass', '#b98b3b', .35, metal=1)

# ---------- clothes ----------
put('trousers', trousers, (-2.6, -2.6, 1.0), (2.6, 2.6, 10.0), .038, mden, dusty('#3e4a5c', 5.2, .6, .12, 1))
put('shirt', shirt, (-3.6, -1.7, 9.0), (3.6, 1.7, 15.6), .036, mshirt, dusty('#8c9aa0', 0, 0, .06, 2))
for a, b in ((SHR, ELR), (SHL, ELL_)): c = upto(a, b, .70); put('cuff', cuff(a, b), c - 1.0, c + 1.0, .024, mshirt, dusty('#98a5aa', 0, 0, .05, 3))
def armcol(v): b = lin('#b98260'); return np.clip(b * (1 + .06 * wob(v, 2.5) + .04 * wob(v, 9))[:, None], 0, 1)
for e, w, s_ in ((ELR, WRR, SHR), (ELL_, WRL, SHL)): put('arm', arm(e, w, s_), np.minimum(np.minimum(e, w), upto(s_, e, .55)) - .8, np.maximum(np.maximum(e, w), upto(s_, e, .55)) + .8, .026, skin, armcol)
say('body')
put('vest', vest, (-2.3, -1.7, 9.1), (2.3, 1.7, 15.7), .026, mvest, dusty('#f0621c', 0, 0, .07, 4))
put('tapeedge', stripe(.028, .24), (-2.3, -1.8, 9.6), (2.3, 1.8, 15.6), .022, lime); put('tape', stripe(.050, .145), (-2.3, -1.8, 9.6), (2.3, 1.8, 15.6), .021, tape)
# open shirt collar
def collar(p):
    x, y, z = p.T; rho = np.hypot(x, (y - .1) / 1.08); t = z - 14.75; d = np.abs(rho - (.66 + .13 * t + .02 * np.sin(4 * z + 3 * x))) - .05
    d = smax(d, z - (15.42 - .28 * (y - .1)), .05); d = np.maximum(d, 14.55 - z); return smax(d, np.where(y > .1, .05 + .75 * np.maximum(z - 14.6, 0) - np.abs(x), -1), .04)
put('collar', collar, (-1.2, -1.2, 14.4), (1.2, 1.4, 15.9), .02, mshirt, dusty('#a3b0b4', 0, 0, .05, 5))

for z in (14.1, 13.45, 12.8): q = front(shirt, [0], [z], 2.2)[0]; put('button', lambda p: ell(p, q, (.085, .05, .085)), q - .15, q + .15, .012, material('pearl', '#e9e4d6', .3, coat=.5))
put('placket', lambda p: smax(np.maximum(shirt(p) - .022, -shirt(p) - .03), np.maximum(np.abs(p[:, 0]) - .17, np.maximum(12.2 - p[:, 2], .3 - p[:, 1])), .02), (-.3, .2, 12), (.3, 1.7, 14.9), .02, mshirt, dusty('#98a6ac', 0, 0, .05, 3))

# belt with pouches
TB = lambda p: np.minimum(torso(p) - .16, su(ell(p, (0, -.05, 9.35), (1.56, 1.16, 1.35)), np.minimum(L0(p), L1(p)), .35) - .07)
belt = lambda p: smax(np.maximum(TB(p) - .10, -(TB(p) + .10)), np.abs(p[:, 2] - 9.22) - .21, .04)
put('belt', belt, (-2.3, -2, 8.8), (2.3, 2, 9.6), .024, leather, dusty('#5a3a20', 0, 0, .15, 6))
y0 = float(front(TB, [0], [9.22], 2.2)[0, 1]) + .12
put('buckle', lambda p: np.maximum(box(p, (0, y0, 9.22), (.33, .06, .27), .05), -box(p, (0, y0, 9.22), (.20, .2, .14), .04)), (-.5, y0 - .3, 8.8), (.5, y0 + .3, 9.7), .017, brass)
def pouch(x, y, w, h, d, yaw, z=8.75):
    q = local((x, y, z), (math.cos(yaw), math.sin(yaw), 0), (-math.sin(yaw), math.cos(yaw), 0))
    def f(p):
        a = q(p); b = box(a, (0, 0, 0), (w, d, h), .13); lid = box(a, (0, .05, h - .16), (w + .05, d + .04, .24), .08); return np.minimum(b + .012 * wob(p, 4), lid) - .008 * np.sin(a[:, 0] * 0)
    put('pouch', f, (x - 1.1, y - 1.1, z - 1.1), (x + 1.1, y + 1.1, z + 1.1), .026, leather, dusty('#6d4726', 0, 0, .16, 8)); n = q
    c = np.array([x, y, z]) + np.array([-math.sin(yaw), math.cos(yaw), 0]) * (d + .10) + np.array([0, 0, h - .28]); put('stud', lambda p: ell(p, c, (.07, .07, .07)), c - .12, c + .12, .015, brass)
pouch(-1.05, 1.12, .42, .52, .20, .55); pouch(1.02, 1.14, .36, .44, .20, -.5); pouch(-1.66, -.35, .46, .62, .22, 1.62)
# tape measure and a claw hammer hanging at the back of the belt
put('measure', lambda p: box(p, (.0, -1.62, 8.95), (.34, .17, .34), .13), (-.6, -2.1, 8.4), (.6, -1.2, 9.5), .02, material('yellow', '#e8b414', .35, coat=.4))
hq = local((1.0, -1.42, 8.2), (.12, .05, 1), (1, 0, 0)); put('clawhandle', lambda p: cap(hq(p), (-1.5, 0, 0), (.9, 0, 0), .13, .10), (.2, -2.2, 6.3), (1.8, -.8, 9.6), .02, material('red', '#a3231c', .45, coat=.3))
put('claw', lambda p: su(cap(hq(p), (.95, -.45, 0), (.95, .1, 0), .17, .13), cap(hq(p), (.95, .1, 0), (.72, .62, 0), .12, .05), .08), (.0, -2.2, 8.4), (2.0, -.8, 9.9), .018, steel)

# knee pads, cargo pockets, boots
for i in (0, 1):
    k, a, h = KNEE[i], ANK[i], HIP[i]
    put('kneepad', lambda p: smax(ell(p, k + A(0, .30, -.05), (.60, .62, .80)), .28 - (p[:, 1] - k[1]), .08) - .028 * np.maximum(np.sin((p[:, 2] - k[2]) * 9), 0), k - 1.3, k + 1.4, .024, dark)
    m = upto(h, k, .58); sx = 1 if i == 0 else -1; q = local(m + A(sx * .80, -.05, 0), (0, 1, 0), (sx, 0, .05))
    put('cargo', lambda p: np.minimum(box(q(p), (0, 0, 0), (.52, .13, .62), .10) - .02 * wob(p, 2.2, i), box(q(p), (0, .05, -.48 * -sx), (.56, .14, .20), .07)), m - 1.7, m + 1.7, .028, mden, dusty('#44516a', 5, .4, .12, 9 + i))
    f0 = lambda p: cap(p, a + A(0, -.03, .75), a + A(0, 0, -.1), .64, .57)
    upper = lambda p: smax(su(su(f0(p), cap(p, a + A(0, -.05, -.45), a + A(0, 1.15, -.62), .60, .50), .3), ell(p, a + A(0, 1.25, -.62), (.60, .72, .50)), .2), .30 - p[:, 2], .04) - .012 * wob(p, 3, i)
    put('boot', upper, a + A(-1, -1.1, -1.2), a + A(1, 2.4, 1.6), .026, leather, dusty('#9a6a38', 1.5, .55, .14, 12 + i))
    def sole(p):
        x, y = p[:, 0] - a[0], p[:, 1] - a[1]; w = np.interp(y, [-.7, 0, .5, 1.3, 1.95], [.44, .50, .46, .63, .40]); e = np.maximum(np.abs(x) - w, np.abs(y - .62) - 1.32); e = smax(e, np.hypot(x, y - 1.25) - .78 * (1) - 9 * (y < 1.25), .1)
        tread = .06 * (np.sin(y * 17) > .2) * (np.abs(x) > w - .12) * (p[:, 2] < .26); return smax(e + tread, np.abs(p[:, 2] - .20) - .20, .05)
    put('sole', sole, a + A(-1, -1.1, -1.3), a + A(1, 2.4, -.6), .024, dark)
    lace = [(np.stack([a[0] + .34 * np.sin(t) * s, np.full(9, a[1] + y) + .06 * np.cos(t), np.full(9, a[2] + z) + .10 * np.sin(t)], -1), np.full(9, .035)) for s in (1, -1) for y, z in ((.60, .55), (.62, .30), (.68, .06), (.86, -.10)) for t in [np.linspace(-1.2, 1.2, 9)]]
    tubes('lace', lace, [material('lace', '#d9c48f', .8)])
say('clothes')

# ---------- hands, sledgehammer, toolbox ----------
ax = h1 - h0; ax /= np.linalg.norm(ax); GR = h0 + ax * ((HAR - h0) @ ax)
fist('gloveR', GR, ax, WRR + (GR - HAR) * .5, glove, dusty('#c79a5b', 0, 0, .14, 20), r=.19, s=1.12)
def grain(v): t = (v - h0) @ ax; b = lin('#b07a3f'); return np.clip(b * (1 + .16 * np.sin(v[:, 0] * 23 + 2.5 * np.sin(t * .9)) + .1 * wob(v, 3))[:, None], 0, 1)
put('handle', lambda p: cap(p, h0, h1 + ax * .3, .185, .15), np.minimum(h0, h1) - .5, np.maximum(h0, h1) + .6, .024, wood, grain)
hf = local(h1, (1, 0, 0), ax)
def maul(p):
    q = hf(p); x = np.abs(q[:, 0]); w = np.interp(x, [0, .35, .5, .95, 1.1], [.40, .40, .47, .49, .42]); e = np.maximum(np.abs(q[:, 1]), np.abs(q[:, 2])); o = (np.abs(q[:, 1]) + np.abs(q[:, 2])) * .7071; return smax(smax(np.maximum(e, o * 1.13) - w, x - 1.08, .06), -9 + 0 * x, .01) - .008 * wob(p, 4)
put('maul', maul, h1 - 1.6, h1 + 1.6, .024, steel)
G2 = HAL + A(.02, .06, -.30); fist('gloveL', G2, (0, 1, 0), WRL, glove, dusty('#c79a5b', 0, 0, .14, 21), r=.15, s=1.12)
bx = A(2.86, .41, 6.35); red = material('boxred', vcol=True, rough=.38, spec=.5, coat=.35, bump=(4, .006)); worn = dusty('#b3261c', 6.0, .22, .06, 22, '#6a4a36')
def tbox(p):
    q = p - bx; z = q[:, 2]; w = np.interp(z, [-.9, .45, .95], [.74, .78, .34]); d = np.maximum(np.maximum(np.abs(q[:, 0]) - w, np.abs(q[:, 1]) - 1.85), np.abs(z) - .92); d = smax(d, -9 + 0 * z, .05) - .03
    return np.maximum(d, -(np.abs(z - .42) - .022)) + .0 
put('toolbox', tbox, bx - A(1.1, 2.2, 1.2), bx + A(1.1, 2.2, 1.2), .026, red, worn)
put('boxcore', lambda p: box(p - bx, (0, 0, .35), (.70, 1.78, .3), .03), bx - A(1, 2.1, .3), bx + A(1, 2.1, .9), .04, dark)
for y in (-1.0, 1.0): put('latch', lambda p: np.minimum(box(p - bx, (-.80, y, .40), (.06, .20, .27), .03), box(p - bx, (.80, y, .40), (.06, .20, .27), .03)), bx - A(1, 2, .1), bx + A(1, 2, .9), .02, steel)
tubes('grip', [(np.array([(2.82, -.75, 7.2), (2.82, -.75, 8.05), (2.82, -.60, 8.42), (2.82, -.3, 8.51), (2.82, 1.1, 8.51), (2.82, 1.42, 8.42), (2.82, 1.57, 8.05), (2.82, 1.57, 7.2)], np.float32), np.full(8, .11))], [steel], None, 4)
say('hands')

# ---------- head ----------
F = {**BASE, 'skin': '#c08a66', 'lip': '#a0665a', 'hair': '#1d1714', 'iris': '#4a2f1c', 'wide': 1.03, 'jw': .54, 'chin': .16, 'nr': 1.16, 'nw': 1.10, 'hump': .035, 'np': .02, 'brow': 1.15, 'stubble': .42, 'fold': .5, 'bags': .35, 'neck': .47, 'open': .86, 'tilt': .01, 'fat': .15}
root = link('head', None); root.location = flip(HD[None])[0]; root.scale = (HS,) * 3; root.rotation_euler = (math.radians(4), 0, math.radians(-14))
hf_ = head_field(F); hfn = head_field(F, False)
sculpt('face', hf_, (-1.05, -1.25, -2.1), (1.05, 1.25, 1.3), .011, skin, root, lambda v: skin_color(F, v)); eyes(F, root, (.05, -.02))
crop(F['hair'], n=2600, L=.045)(F, hfn, root); brows(F, hfn, root, shades(F['hair'], .5, name='brow'), thick=1.5, arch=.05, n=170)
# moustache: strands combed outwards and down
mz = -.63; st = []; n = 1500; sx = rng.choice([-1, 1], n); t = rng.uniform(0, 1, n) ** .8; v = rng.uniform(0, 1, n); x = -.03 + .34 * t; z = mz + .175 - .09 * t ** 1.6 - v * .085 * (1 - .4 * t); L = .13 * (1 - .25 * t) * rng.uniform(.7, 1.1, n); pts = []
for k in np.linspace(0, 1, 6):
    q = front(hfn, sx * (x + L * k * (.35 + .75 * t)), z - L * k * (1 - .45 * t)); q[:, 1] += .012 + .085 * np.sin(k * 2.7) * (1 - .55 * t); pts.append(q)
tubes('moustache', [(q, .0115 * np.array([.8, 1, 1, .9, .6, .15])) for q in np.stack(pts, 1)], shades(F['hair'], .5, (.8, 1.1, 1.5, 2.1), 'mous'), root, 1)
# the same moustache as one piece for the light model
sculpt('G_moustache', lambda p: smax(np.maximum(hfn(p) - .085, -hfn(p) - .04), np.maximum(np.abs(p[:, 2] - mz - .125 + .30 * p[:, 0] ** 2 * 3) - .075 + .10 * np.abs(p[:, 0]), np.maximum(np.abs(p[:, 0]) - .38, .4 - p[:, 1])), .03), (-.5, .3, -.95), (.5, 1.2, -.3), .02, material('G_hair', '#1d1714', .7), root).hide_render = True
# hard hat
gr = material('hatgreen', vcol=True, rough=.3, spec=.5, coat=.5); hc = dusty('#1f7a45', -9, 0, .05, 30)
def dome(p):
    x, y, z = p.T; d = ell(p, (0, -.13, .42), (1.00, 1.18, .98)); rib = np.minimum(np.abs(x), np.abs(np.abs(x) - .30)) ; d = d - .055 * smooth(.09, .05, rib) * smooth(.62, .85, z) * smooth(1.15, .7, np.abs(y + .1)); return d
def hat(p):
    x, y, z = p.T; s = z - (.47 - .16 * np.maximum(y - .75, 0) - .05 * x * x); e = (np.sqrt((x / 1.13) ** 2 + ((y + .06) / (1.33 + .26 * smooth(0, .9, y))) ** 2) - 1) * 1.15
    shell = smax(np.maximum(dome(p), -(dome(p) + .07)), .46 - z, .03); brim = np.maximum(smax(np.abs(s) - .035, e, .04), -(dome(p) + .07)); return su(shell, brim, .07)
hr = link('hat', None, root); hr.rotation_euler = (math.radians(3), 0, 0); hr.location = (0, 0, .10)
sculpt('hat', hat, (-1.3, -1.6, .1), (1.3, 1.8, 1.6), .0135, gr, hr, hc); sculpt('sweatband', lambda p: np.maximum(np.abs(dome(p) + .12) - .045, np.abs(p[:, 2] - .42) - .09), (-1.1, -1.4, .2), (1.1, 1.2, .65), .018, dark, hr)
c0 = front(dome, [0], [.86])[0]; sculpt('badge', lambda p: smax(np.maximum(dome(p) - .035, -dome(p) - .02), np.maximum(np.hypot(p[:, 0], p[:, 2] - .86) - .17, -p[:, 1]), .01), (-.3, .3, .55), (.3, 1.4, 1.15), .011, material('white', '#eceae2', .35, coat=.4), hr)
def onskin(q, off=.035): # push points out of the head until they lie on it
    q = q.copy()
    for _ in range(60):
        f = hfn(q); g = np.stack([hfn(q + e) - f for e in np.eye(3, dtype=np.float32) * .01], -1); g /= np.linalg.norm(g, axis=1, keepdims=True) + 1e-6; q += g * np.maximum(off - f, 0)[:, None] * .8
    return q
for s in (1, -1): q = np.linspace(0, 1, 26)[:, None]; P0, P1, P2 = A(s * .95, .05, .50), A(s * .86, .30, -.72), A(0, .52, -1.22); tubes('strap', [(onskin((1 - q) ** 2 * P0 + 2 * q * (1 - q) * P1 + q * q * P2), np.full(26, .034))], [dark], root)
say('head')

# ---------- flags, painted on: big on the back so that the player sees it from above ----------
def flag(name, x, z, w, h, back, lift=.05, nx=30, nz=22):
    from PIL import Image
    g = (lambda p: VT(p * A(1, -1, 1))) if back else VT; u, v = [a.ravel() for a in np.meshgrid(np.linspace(0, 1, nx), np.linspace(0, 1, nz))]
    q = front(g, x + ((u - .5) if back else (.5 - u)) * w, z + (v - .5) * h, 2.2); q[:, 1] += lift
    if back: q[:, 1] *= -1
    a = (np.arange(nz - 1)[:, None] * nx + np.arange(nx - 1)).ravel(); path = os.path.abspath('flags/ir.png'); im = np.asarray(Image.open(path).convert('RGB').resize((nx, nz), Image.LANCZOS), np.float32)[::-1].reshape(-1, 3) / 255
    o = add_mesh(name, q, np.stack([a, a + 1, a + nx + 1, a + nx], -1), bpy.data.materials.get('flagpic') or picture('flagpic', path), None, lin(im)); uv = o.data.uv_layers.new(); k = np.empty(len(o.data.loops), np.int32); o.data.loops.foreach_get('vertex_index', k); uv.data.foreach_set('uv', np.stack([u[k], v[k]], -1).astype(np.float32).ravel())
flag('flagfront', .62, 12.35, .62, .42, False); flag('flagback', 0, 12.75, 1.75, 1.18, True)
say('flags')

# ---------- the light model for the game ----------
def export(target=5200):
    dg = bpy.context.evaluated_depsgraph_get(); parts = []
    want = dict(face=700, trousers=620, shirt=560, vest=620, hat=420, gloveR=300, gloveL=300, boot=170, sole=70, toolbox=140, tape=460, tapeedge=420, maul=120, handle=40, belt=110, collar=90, arm=90, cuff=70, kneepad=170, cargo=50, pouch=60, G_moustache=60, badge=24, measure=30, clawhandle=20, claw=50, grip=70, buckle=24, placket=40, eye=50, sweatband=0, boxcore=0, flagfront=260, flagback=640, latch=0, strap=50)
    for o in list(S.objects):
        name = o.name.split('.')[0]; n = want.get(name, 0)
        if not n or o.type not in ('MESH', 'CURVE'): continue
        me = bpy.data.meshes.new_from_object(o.evaluated_get(dg)); me.transform(o.matrix_world); mat = o.data.materials[0]
        base = np.array(mat.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value[:3])
        t = bpy.data.objects.new('low', me); S.collection.objects.link(t); tris = sum(len(p.vertices) - 2 for p in me.polygons)
        if tris > n: m = t.modifiers.new('d', 'DECIMATE'); m.ratio = n / tris; m.use_collapse_triangulate = True
        bpy.context.view_layer.update(); lo = bpy.data.meshes.new_from_object(t.evaluated_get(bpy.context.evaluated_depsgraph_get())); lo.calc_loop_triangles()
        V = np.empty(len(lo.vertices) * 3, np.float32); lo.vertices.foreach_get('co', V); I = np.empty(len(lo.loop_triangles) * 3, np.int32); lo.loop_triangles.foreach_get('vertices', I)
        N = np.empty(len(V), np.float32); lo.vertices.foreach_get('normal', N)
        if 'Col' in lo.color_attributes: C = np.empty(len(lo.vertices) * 4, np.float32); lo.color_attributes['Col'].data.foreach_get('color', C); C = C.reshape(-1, 4)[:, :3]
        else: C = np.tile(base, (len(lo.vertices), 1))
        parts.append((V.reshape(-1, 3), N.reshape(-1, 3), C, I.reshape(-1, 3))); print('PART', name, len(I) // 3); bpy.data.objects.remove(t)
    o = 0; V, N, C, I = [], [], [], []
    for v, n, c, i in parts: V.append(v); N.append(n); C.append(c); I.append(i + o); o += len(v)
    V, N, C, I = map(np.concatenate, (V, N, C, I))
    from mathutils.bvhtree import BVHTree   # soft shadows of the figure on itself, stored in the colours
    ground = len(V); W = np.concatenate([V, [[-30, -30, 0], [30, -30, 0], [30, 30, 0], [-30, 30, 0]]]); tree = BVHTree.FromPolygons(W.tolist(), I.tolist() + [[ground, ground + 1, ground + 2], [ground, ground + 2, ground + 3]])
    D = rng.normal(0, 1, (40, 3)); D /= np.linalg.norm(D, axis=1, keepdims=True); ao = np.empty(len(V))
    for k in range(len(V)):
        n = Vector(N[k]); p = Vector(V[k]) + n * .06; hit = tot = 0
        for d in D:
            d = Vector(d); c = d.dot(n)
            if c < 0: d = -d; c = -c
            tot += c; r = tree.ray_cast(p, d, 3.5); hit += c * (1 - r[3] / 3.5) if r[0] is not None else 0
        ao[k] = 1 - hit / tot
    C = np.clip(C * (.30 + .78 * ao)[:, None], 0, 1)
    G = np.stack([-V[:, 0], V[:, 2], -V[:, 1]], -1) * .142; Gn = np.stack([-N[:, 0], N[:, 2], -N[:, 1]], -1)   # game space: y up, he looks towards +z
    G = np.stack([-G[:, 0], G[:, 1], G[:, 2]], -1) if False else G
    a = np.array([len(G), len(I)], np.uint32); lo_, hi_ = G.min(0), G.max(0); s = (hi_ - lo_)
    with open(f'{out}/iran-dozer.bin', 'wb') as fh:
        fh.write(a.tobytes()); fh.write(np.concatenate([lo_, s]).astype(np.float32).tobytes()); fh.write(np.round((G - lo_) / s * 65535).astype(np.uint16).tobytes()); fh.write(I.astype(np.uint16).tobytes()); fh.write(np.round(Gn * 127).astype(np.int8).tobytes()); fh.write(np.round(np.clip(C, 0, 1) ** (1 / 2.2) * 255).astype(np.uint8).tobytes())
    print('GAME', len(G), 'vertices', len(I), 'triangles', lo_, hi_); return V, I, C
V, I, C = export(); say('export')
me = bpy.data.meshes.new('game'); me.from_pydata(V.tolist(), [], I.tolist()); me.polygons.foreach_set('use_smooth', np.ones(len(I), bool)); ca = me.color_attributes.new('Col', 'FLOAT_COLOR', 'POINT'); ca.data.foreach_set('color', np.c_[C, np.ones(len(C))].astype(np.float32).ravel()); me.materials.append(material('game', vcol=True, rough=.85, spec=.2)); low = link('game', me); low.hide_render = True

# ---------- a corner of a building site ----------
sand = material('sand', None, .95, bump=(1.1, .25), vcol=True, spec=.2)
gx, gy = [a.ravel() for a in np.meshgrid(np.linspace(-45, 45, 260), np.linspace(-45, 45, 260))]; gp = np.stack([gx, gy, 0 * gx], -1).astype(np.float32); rr = np.hypot(gx, gy)
gz = (.22 * wob(gp, .5) + .10 * wob(gp, 1.7)) * smooth(2.5, 7, rr) - .02; gp[:, 2] = gz; j = (np.arange(259)[:, None] * 260 + np.arange(259)).ravel()
add_mesh('ground', gp, np.stack([j, j + 1, j + 261, j + 260], -1), sand, None, np.clip(lin('#b8945f') * (1 + .14 * wob(gp, .7, 3) + .08 * wob(gp, 3, 5))[:, None], 0, 1)); props = [bpy.data.objects['ground']]
brick = material('brick', None, .9, bump=(4, .05), vcol=True); r2 = np.random.default_rng(4)
def lay(x, y, z, yaw, k): c = A(x, y, z); q = local(c, (math.cos(yaw), math.sin(yaw), 0), (-math.sin(yaw), math.cos(yaw), 0)); put('brick', lambda p: box(q(p), (0, 0, 0), (1.05, .5, .34), .05) + .02 * wob(p, 3, k), c - 1.4, c + 1.4, .05, brick, dusty(('#a4502f', '#964629', '#b15c38')[k % 3], z + .2, .25, .12, k)); props.append(S.objects[-1])
for k in range(11): lay(-5.4 + (k % 4) * 2.16 * .98 - 1.05 * (k // 4 % 2), -4.2 + r2.normal(0, .05), .36 + (k // 4) * .72, r2.normal(0, .03), k)
lay(4.6, 3.4, .33, .7, 12); lay(-4.0, 3.0, .33, -.4, 13)

def light(loc, target, size, power, color=(1, 1, 1)):
    l = bpy.data.lights.new('l', 'AREA'); l.size = size; l.energy = power; l.color = color; o = link('l', l); o.location = loc; o.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
def shot(name, loc, target, lens, w, h, samples):
    c = bpy.data.cameras.new('c'); c.lens = lens; c.sensor_fit = 'VERTICAL'; c.sensor_height = 24; o = link('c', c); o.location = loc; o.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); S.camera = o
    S.render.engine = 'CYCLES'; S.cycles.samples = samples; S.cycles.use_denoising = True; S.cycles.denoiser = 'OPENIMAGEDENOISE'; S.render.resolution_x, S.render.resolution_y = w, h; S.view_settings.view_transform = 'AgX'; S.view_settings.look = 'AgX - Medium High Contrast'
    S.render.filepath = os.path.abspath(f'{out}/{name}.png'); bpy.ops.render.render(write_still=True); say('render ' + name)
w = bpy.data.worlds.new('w'); w.use_nodes = True; S.world = w; b = w.node_tree.nodes['Background']; b.inputs[0].default_value = (.42, .52, .66, 1); b.inputs[1].default_value = .55
sun = bpy.data.lights.new('sun', 'SUN'); sun.energy = 4.2; sun.angle = .03; sun.color = (1, .86, .68); so = link('sun', sun); so.rotation_euler = (math.radians(48), 0, math.radians(-42))
light((14, 10, 16), (0, 0, 11), 8, 2600, (1, .8, .55)); light((10, -22, 12), (0, 0, 10), 12, 1500, (.8, .88, 1))
which = sys.argv[2] if len(sys.argv) > 2 else 'all'; K = 40 if which == 'draft' else 80
shot('front', (-9, -44, 15), (0, 0, 9.0), 46, 880, 1100, K); shot('face', (-3.5, -19, 17.2), (-.2, 0, 15.6), 62, 800, 800, K); shot('back', (17, 34, 30), (0, 0, 9.0), 46, 700, 875, K)
for o in S.objects:
    if o.type in ('MESH', 'CURVE') and o not in props: o.hide_render = o is not low
shot('game', (-14, -36, 34), (0, 0, 8.6), 46, 700, 875, 40)
sys.stdout.flush(); os._exit(0)
