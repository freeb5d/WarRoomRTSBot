"""Iran's Command Center: a brick fort let into the rock, a tiled iwan with a blast door, two wind towers, a command post on the summit.
python art/units/iran_hq.py out"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from blocks import *
out = sys.argv[1]; os.makedirs(out, exist_ok=True); bpy.ops.wm.read_factory_settings(use_empty=True)
ROCKC, BRICKC, BRICKD, CREAM, STONEC, DARK, STEEL, TEAL, GREEN, GOLD, WOOD = '#8d7557', '#b0663f', '#8d4c30', '#d8c092', '#c2a87c', '#171412', '#5f6765', '#159a9c', '#2f8f45', '#c99a35', '#5b3d24'

from kit import ell as ss_ell
A3 = lambda *v: np.array(v, F32)
# ---------- the hill ----------
def hill(p):
    q = p.copy(); q[:, 0] += .7 * wob(p, .33, 1); q[:, 2] += .7 * wob(p, .31, 4)
    d = su(su(su(ss_ell(q, (0, -1.5, -4.6), (10.8, 10.2, 6.6)), ss_ell(q, (-8.6, -1, -3.2), (4.6, 7.2, 5.6)), 1.2), ss_ell(q, (8.8, -1, -2.8), (4.4, 6.0, 5.4)), 1.2), ss_ell(q, (3.4, -1, -7.4), (6.6, 11.2, 3.0)), 1.0)
    s = p[:, 1] / 1.25 + .5 * wob(p, .22, 2); ledge = np.abs(s - np.round(s)) * 2          # layers of stone
    d = d + .42 * ledge ** 2 - .30 * wob(p * A3(1, .35, 1), .95, 5) - .12 * wob(p, 2.3, 6)
    d = np.maximum(d, p[:, 1] - 8.55); d = np.maximum(d, -.1 - p[:, 1]); d = np.maximum(d, np.maximum(np.abs(p[:, 0]) - 12.0, np.abs(p[:, 2]) - 10.0)); return d
def hillcol(V, g):
    t = smooth(-.2, .8, g[:, 1] + .3 * wob(V, .8))[:, None]; band = (.5 + .5 * np.sin(V[:, 1] * 3.3 + 2 * wob(V, .25)))[:, None]
    return (lin('#7d6249') * (1 - band) + lin('#96765a') * band) * (1 - t) + lin('#b59a70') * t
rock(hill, (-12.6, -.4, -10.6), (12.6, 9.4, 3.6), .17, 7000, hillcol)
for x, z, r, s in ((-11.0, 3.6, 1.1, 1), (-10.4, 5.0, .6, 2), (11.2, 4.0, .9, 3), (11.4, 9.0, .55, 5), (-11.3, 8.8, .7, 7)):
    c = np.array([x, r * .35, z], F32); rock(lambda p: ss_ell(p, c, (r, r * .75, r * .85)) - .22 * r * wob(p, 1.6 / r, s), c - 1.4 * r, c + 1.4 * r, r / 9, 150, hillcol)

# ---------- terrace ----------
box(24.2, .36, 9.6, '#c4ab7f', 0, 0, 5.4, PAVE, ch=.10); box(23.2, .30, 6, '#b89f76', 0, 0, -2, PAVE)
for i in range(3): box(8.4 - i * .5, .12 * (3 - i), .42, STONEC, 0, 0, 10.35 + .42 * i - .3, STONE, ch=.03)
for s in (-1, 1):
    for i in range(4): box(1.55, .34, .34, '#a88f66', s * (5.6 + i * 1.75), .3, 9.98, GRAIN, ch=.06)

# ---------- the fort ----------
box(13.6, 1.1, 7.4, STONEC, 0, .3, 1.7, STONE, ch=.10, top=(.985, .985)); box(13.0, 5.9, 6.8, BRICKC, 0, 1.4, 1.7, BRICK, ch=.05, top=(.965, .965))
box(13.0, .22, 6.8, CREAM, 0, 7.25, 1.7, GRAIN, ch=.05); box(13.4, .30, 7.2, CREAM, 0, 7.72, 1.7, GRAIN, ch=.06); box(12.7, .06, 6.5, '#9c8766', 0, 8.0, 1.7, PAVE, ch=.01)
for i in range(26):
    x = -6.25 + i * .5
    if abs(x) > 4.3: box(.24, .28, .30, BRICKD, x, 7.45, 5.12, ch=.03)
for s in (-1, 1):
    for i in range(13): box(.30, .28, .24, BRICKD, s * 6.52, 7.45, -1.3 + i * .5, ch=.03)
    # parapet with stepped merlons
    for i in range(6): z = -1.1 + i * 1.12; box(.34, .55, .92, BRICKC, s * 6.4, 8.02, z, BRICK, ch=.03); box(.34, .30, .46, BRICKC, s * 6.4, 8.57, z, BRICK, ch=.03); box(.42, .08, .54, CREAM, s * 6.4, 8.87, z, ch=.02)
    for i in range(2): x = s * (4.75 + i * 1.12); box(.92, .55, .34, BRICKC, x, 8.02, 4.95, BRICK, ch=.03); box(.46, .30, .34, BRICKC, x, 8.57, 4.95, BRICK, ch=.03); box(.54, .08, .42, CREAM, x, 8.87, 4.95, ch=.02)
    # corner buttress
    box(1.0, 6.0, 1.0, BRICKD, s * 6.5, .3, 5.0, BRICK, ch=.05, top=(.72, .72)); box(.95, .22, .95, CREAM, s * 6.5, 6.25, 5.0, ch=.05)
    for z in (-.4, 2.2): box(.8, 5.6, .9, BRICKD, s * 6.65, .3, z, BRICK, ch=.05, top=(.6, .8))
    # tiled band and a blind niche with a wooden lattice
    box(2.05, .80, .10, '#ffffff', s * 5.18, 6.32, 5.04, TILE, ch=.01, rx=-.018); 
    for y in (6.22, 7.12): box(2.15, .10, .16, CREAM, s * 5.18, y, 5.03, ch=.02)
    archwall(1.75, 3.7, .62, 1.9, .85, .30, CREAM, s * 5.12, 1.75, 5.32, GRAIN, n=14); box(1.3, 2.9, .06, '#241a12', s * 5.12, 1.75, 5.07)
    for i in range(5): box(.05, 2.7, .05, WOOD, s * 5.12 - .44 + i * .22, 1.75, 5.16, ch=.005)
    for i in range(10): box(1.2, .05, .05, WOOD, s * 5.12, 1.9 + i * .26, 5.18, ch=.005)
    box(1.95, .16, .42, STONEC, s * 5.12, 1.6, 5.2, ch=.03)

# ---------- iwan ----------
W, H, a, sp, ri, Z = 8.3, 9.2, 2.75, 2.7, 2.75, 6.55
archwall(W, H, a, sp, ri, 1.7, CREAM, 0, .3, Z, GRAIN, sk=GRAIN)
archwall(6.9, 7.0, a + .32, sp, ri + .32, .12, '#ffffff', 0, .3, Z + .09, TILE, soffit=CREAM)
A_ = arch(a + .16, sp, ri + .16, 34); P = np.c_[A_[:, 0], A_[:, 1] + .3, np.full(len(A_), Z + .10)]; sweep(P, ring(.17, 8), TEAL, up=(0, 0, 1))
tw = np.linspace(0, 1, 90); Q = np.stack([np.interp(tw, np.linspace(0, 1, len(P)), P[:, i]) for i in range(3)], 1); # a thin gold cord wound round the turquoise one
sweep(Q + np.stack([.12 * np.cos(tw * 150), .12 * np.sin(tw * 150), .10 + .04 * np.sin(tw * 150)], 1), ring(.045, 4), GOLD)
for s in (-1, 1):
    box(.24, 7.1, .26, TEAL, s * 3.58, .3, Z + .05, ch=.05); box(.32, 8.6, .34, CREAM, s * 4.02, .3, Z + .04, GRAIN, ch=.06)
    turn([(.0, 0), (.30, 0), (.30, .25), (.20, .38), (.17, .5), (.165, 7.4), (.22, 7.55), (.30, 7.7), (.30, 7.9), (0, 7.9)], '#d3b885', s * 4.34, .3, Z - .1, 12)
    turn([(.36, 0), (.40, .1), (.30, .42), (.13, .72), (.05, .92), (.0, 1.05)], TEAL, s * 4.02, 9.72, Z - .35, 12, round_=True); drum(.42, .24, CREAM, s * 4.02, 9.5, Z - .35, 12)
box(7.4, .22, .28, TEAL, 0, 7.32, Z + .04, ch=.05); box(8.6, .20, 1.95, CREAM, 0, 9.4, Z - .85, ch=.05); box(8.9, .16, 2.15, STONEC, 0, 9.58, Z - .85, ch=.05); box(6.6, .7, 1.5, BRICKC, 0, 9.72, Z - .9, BRICK, ch=.04); box(6.8, .12, 1.65, CREAM, 0, 10.42, Z - .9, ch=.03)
for s in (-1, 1): box(2.2, 1.45, .10, '#ffffff', s * 2.55, 7.72, Z + .02, TILE, ch=.01)
# flag, stripes as solid cloth on a board, the emblem drawn from the real flag
box(2.66, 1.62, .12, '#e9e2cf', 0, 7.64, Z + .04, ch=.03)
from PIL import Image
fl = np.asarray(Image.open('flags/ir.png').convert('RGB').resize((160, 120), Image.LANCZOS), np.float32)[::-1] / 255
def flag(cx, cy, z, w, h):
    f = lambda x0, x1, y0, y1: (lambda u, v: np.stack([cx + (x0 + (x1 - x0) * u - .5) * w, cy + (y0 + (y1 - y0) * v - .5) * h, 0 * u + z], -1))
    for x0, x1, y0, y1 in ((0, 1, 0, 1 / 3), (0, 1, 2 / 3, 1), (0, .36, 1 / 3, 2 / 3), (.64, 1, 1 / 3, 2 / 3)): j, i = int((y0 + y1) * 60), int((x0 + x1) * 80); m = 10 if y1 < .5 else 110 if y0 > .5 else j; sheet(f(x0, x1, y0, y1), 2, 2, lin(fl[m, 8]))
    p = sheet(f(.36, .64, 1 / 3, 2 / 3), 40, 34, '#ffffff'); ii = np.clip((np.linspace(.36, .64, 40) * 160).astype(int), 0, 159); jj = np.clip((np.linspace(1 / 3, 2 / 3, 34) * 120).astype(int), 0, 119); p[2][:] = lin(fl[np.ix_(jj, ii)].reshape(-1, 3))
flag(0, 8.45, Z + .175, 2.4, 1.36)
# inside: a lit hall behind the blast door
box(5.6, .06, 3.4, '#8c7a5e', 0, .34, Z - 1.6, PAVE, ch=.01); box(5.5, 6, .1, '#2a2119', 0, .3, Z - 3.6); [box(.1, 6, 2.4, '#4a3b2b', s * 2.78, .3, Z - 2.6) for s in (-1, 1)]
for i in range(3): box(.7, .08, .16, '#ffe2a0', -1.5 + i * 1.5, 4.4, Z - 2.7)
crate(.7, .9, .4, Z - 2.9, .2); crate(.6, 1.6, .4, Z - 2.5, -.3)
DZ = Z - 1.45
for s, sh in ((-1, .95), (1, 1.9)):
    with at(s * (1.4 + sh * .62), .36, DZ):
        box(2.75, 4.5, .26, '#59635f', 0, 0, 0, RIB, ch=.04)
        for y in (.1, 1.5, 2.95, 4.25): box(2.75, .22, .42, '#454e4b', y=y, ch=.04)
        for x in (-1.25, 0, 1.25): box(.20, 4.5, .40, '#454e4b', x, 0, 0, ch=.04)
        for i in range(7): box(.24, .34, .02, GOLD if i % 2 else DARK, -s * 1.0 + (i - 3) * .0, .35 + i * .34, .215, ch=.002)
        for y in (.21, 1.61, 3.06):
            for i in range(6): ball(.045, '#7d8783', -1.2 + i * .48, y, .22, 6)
box(5.6, .10, .55, '#3d4442', 0, .33, DZ, ch=.02); box(5.5, 1.35, .3, '#3d3126', 0, 4.9, DZ, GRAIN)
for s in (-1, 1): box(.5, .75, .30, STEEL, s * 3.2, 1.5, Z + .22, ch=.04); box(.12, .12, .05, '#7dff6a' if s > 0 else '#ff4c3a', s * 3.2, 2.0, Z + .38, ch=.01)
# ---------- wind towers ----------
def tower(x, z, w, h):
    with at(x, 0, z):
        box(w * 1.14, 1.3, w * 1.14, STONEC, 0, .2, 0, STONE, ch=.10, top=(.94, .94)); b = h * .62; box(w * 1.02, b - 1.4, w * 1.02, BRICKC, 0, 1.5, 0, BRICK, ch=.05, top=(.90, .90)); v = w * .92
        box(v * 1.05, .16, v * 1.05, CREAM, 0, b, 0, ch=.04); box(v * .985, .80, v * .985, '#ffffff', 0, b + .16, 0, TILE, ch=.02); box(v * 1.05, .16, v * 1.05, CREAM, 0, b + .96, 0, ch=.04)
        y0 = b + 1.12; hh = h - y0 - .9; box(v * .55, hh, v * .55, '#1d1611', 0, y0, 0)
        for i in range(4):
            with at(ry=i * math.pi / 2):
                for s in (-1, 1): box(.24, hh, .24, BRICKC, s * (v / 2 - .12), y0, v / 2 - .12, BRICK, ch=.03) if s < 0 else None
                m = 5; g = (v - .48) / m
                for j in range(1, m): box(.09, hh - .1, .62, CREAM, -v / 2 + .24 + j * g, y0, v / 2 - .36, ch=.02)
                for j in range(m): archwall(g - .09, .62, (g - .09) / 2 - .015, .18, .30, .12, CREAM, -v / 2 + .24 + (j + .5) * g, y0 + hh - .62, v / 2 - .06, n=8)
                box(v - .4, .10, .5, BRICKD, 0, y0 + hh * .42, v / 2 - .34, ch=.02)
                for j in range(3): rod((-v * .3 + j * v * .3, y0 + hh * .74, v / 2 - .3), (-v * .3 + j * v * .3, y0 + hh * .74, v / 2 + .62), .055, WOOD)
                if i % 2 == 0: box(.12, 2.4, .10, DARK, 0, 3.2, w * .485); box(.42, .10, .16, CREAM, 0, 5.62, w * .485)
        y1 = y0 + hh; box(v * 1.02, .22, v * 1.02, BRICKD, 0, y1, 0, ch=.04); box(v * 1.14, .20, v * 1.14, CREAM, 0, y1 + .22, 0, ch=.05); box(v * 1.24, .16, v * 1.24, BRICKC, 0, y1 + .42, 0, ch=.05); box(v * .9, .16, v * .9, '#a68e69', 0, y1 + .56, 0, GRAIN)
        for i in range(4):
            with at(ry=i * math.pi / 2): turn([(.17, 0), (.19, .06), (.10, .3), (0, .46)], TEAL, v * .52, y1 + .58, v * .52, 8, round_=True)
tower(-9.7, 5.2, 3.3, 12.6); tower(9.7, 5.2, 3.3, 11.6)
for s in (-1, 1): # walls between fort and towers, with a cloth in the army's colour
    box(1.6, 3.6, .9, BRICKC, s * 7.55, .3, 5.0, BRICK, ch=.04); box(1.7, .18, 1.1, CREAM, s * 7.55, 3.9, 5.0, ch=.04)
    c = lambda u, v: np.stack([s * 9.7 + (u - .5) * 1.25, 1.5 + v * 4.6, 5.2 + 1.72 - .035 * (v * 4.6) + .10 + .05 * np.sin(u * 11 + v * 4)], -1); sheet(c, 9, 12, GREEN); rod((s * 9.7 - .75, 6.12, 6.86), (s * 9.7 + .75, 6.12, 6.86), .05, GOLD)
    for e in (-1, 1): sheet(lambda u, v: c(np.where(e < 0, .06, .88) + u * .06, v) + np.array([0, 0, .012]), 2, 12, GOLD)
    sheet(lambda u, v: c(u, v * .03) + np.array([0, 0, .015]), 9, 2, GOLD)

# ---------- roof of the fort ----------
aircon(5.0, 8.05, 2.8, .1); aircon(5.0, 8.05, 1.0, 0); aircon(-5.1, 8.05, 3.2, 1.57)
turn([(0, 0), (.95, 0), (1.0, .08), (1.0, 1.7), (.92, 1.86), (0, 2.05)], '#c4c0b0', -4.6, 8.35, .4, 18, k=GRAIN); [box(.14, .35, .14, STEEL, -4.6 + .7 * math.cos(i * 1.57 + .78), 8.02, .4 + .7 * math.sin(i * 1.57 + .78)) for i in range(4)]
turn([(1.012, 0), (1.03, .03), (1.03, .22), (1.012, .25)], GREEN, -4.6, 9.3, .4, 18)
pipe([(-3.6, 8.5, .4), (-2.7, 8.5, .4), (-2.7, 8.2, .4), (-2.7, 8.2, 4.2), (-3.6, 8.2, 4.4)], .09, '#8b8f88'); pipe([(4.2, 8.3, 2.8), (2.6, 8.3, 2.8), (2.6, 8.3, -1.2)], .16, '#a9aaa0'); pipe([(4.2, 8.55, 1.0), (3.1, 8.55, 1.0), (3.1, 8.55, -1.2)], .16, '#a9aaa0')
for x, z in ((1.2, 3.6), (-.9, 2.9)): turn([(.22, 0), (.22, .7), (.42, .72), (.40, .86), (.0, 1.05)], '#8f938c', x, 8.05, z, 12)
box(1.2, .28, 1.2, STEEL, .3, 8.05, 1.0, RIB, ch=.05); drum(.10, .2, GOLD, .75, 8.33, 1.0, 8, c=.02); crate(.6, -1.8, 8.05, 1.2, .4)

# ---------- command post on the summit ----------
with at(0, 8.2, -4.3):
    box(9.4, .5, 6.0, STONEC, 0, 0, 0, STONE, ch=.08); box(7.4, 1.35, 4.6, CREAM, 0, .5, 0, STONE, ch=.06); box(7.0, 1.0, 4.2, '#20303a', 0, 1.85, 0, ch=.03, top=(1.04, 1.06))
    for i in range(9): box(.12, 1.05, .16, '#4d5552', -3.44 + i * .86, 1.83, 2.13, rx=.06, ch=.02)
    for s in (-1, 1): [box(.16, 1.05, .12, '#4d5552', s * 3.54, 1.83, -1.7 + i * .85, ch=.02) for i in range(5)]
    for i in range(8): box(.70, .80, .03, ('#4f7f8f', '#6e9fae', '#3f6c7c')[i % 3], -3.01 + i * .86, 1.95, 2.17, rx=.06, ch=.005)
    box(8.3, .30, 5.5, CREAM, 0, 2.85, .1, GRAIN, ch=.08); box(8.5, .14, 5.7, GREEN, 0, 3.02, .1, ch=.04); box(7.9, .10, 5.1, '#9c8766', 0, 3.15, .1, PAVE, ch=.02)
    rail([(-4.5, .5, 2.85), (4.5, .5, 2.85)]); rail([(-4.5, .5, 2.85), (-4.5, .5, -2.6)]); rail([(4.5, .5, 2.85), (4.5, .5, -2.6)])
    box(.95, 1.9, .10, '#3f4a47', 3.0, .5, 2.33, RIB); lamp(-3.9, .5, 2.4, 2.6); ladder(-2.6, .5, 3.7, 2.55); bags(-3.6, 2.6, -1.0, 2.6, 2, .5)
    turn([(1.15, 0), (1.15, .35), (1.05, .4)], '#8f938c', 2.3, 3.2, -.2, 20); t = np.linspace(-.35, np.pi / 2, 9); turn(np.stack([1.45 * np.cos(t), 1.45 * np.sin(t)], 1), '#e6e3d8', 2.3, 4.0, -.2, 20, round_=True)
    for i in range(10): q = np.linspace(-.3, np.pi / 2, 9); an = i * np.pi / 5; sweep(np.stack([2.3 + 1.46 * np.cos(q) * math.cos(an), 4.0 + 1.46 * np.sin(q), -.2 + 1.46 * np.cos(q) * math.sin(an)], 1), rect(.05, .05), '#b5b3a8', up=(math.sin(an) + .01, 0, -math.cos(an)))
    dish(1.35, -1.0, 3.2, .4, .5, .75); mast(-3.0, 3.2, -1.2, 6.4); aircon(-.2, 3.22, -1.8); box(.7, .9, .5, STEEL, -2.0, 3.2, 1.6, ch=.03)
    for x, h in ((3.7, 3.4), (3.3, 2.6)): rod((x, 3.2, -2.1), (x, 3.2 + h, -2.1), .035, '#2c2e2c', 5); drum(.10, .25, '#2c2e2c', x, 3.2, -2.1, 8, c=.02)
for i in range(3): box(1.6, .2 * (3 - i), .36, STONEC, 1.6, 8.04, -1.25 + .36 * i, STONE, ch=.02) # steps up to the post

# ---------- yard ----------
bags(-8.0, 9.2, -5.2, 9.5, 4, .34); bags(-8.0, 9.1, -8.2, 7.4, 4, .34); bags(5.2, 9.5, 8.0, 9.2, 4, .34); bags(8.0, 9.1, 8.2, 7.4, 4, .34)
for s in (-1, 1): # machine gun behind the bags
    with at(s * 6.6, .34, 8.6): [rod((0, 1.05, 0), (.45 * math.cos(i * 2.1 + .5), 0, .45 * math.sin(i * 2.1 + .5)), .035, '#333633', 5) for i in range(3)]; box(.16, .2, .7, '#2b2e2b', 0, 1.02, 0, ch=.02); rod((0, 1.14, .3), (0, 1.16, 1.25), .035, '#1f211f', 6); box(.3, .24, .18, '#565a33', .22, .98, 0, ch=.02); box(.8, .5, .04, '#5d6140', 0, 1.05, .32, ch=.01)
for i, (x, z) in enumerate(((10.9, 8.3), (11.5, 8.2), (11.2, 7.7), (10.4, 8.8), (11.0, 9.0))): barrel(x, .36, z, ('#2f6f73', '#2f6f73', '#a5522a', '#5d6140', '#2f6f73')[i])
for x, y, z, r in ((-10.9, .36, 8.4, .1), (-10.8, 1.2, 8.35, .25), (-9.3, .36, 8.9, -.2), (-11.0, .36, 7.5, 1.5)): crate(.95, x, y, z, r)
lamp(-4.9, .36, 8.2, 5.0, .5); lamp(4.9, .36, 8.2, 5.0, -.5); turn([(.35, 0), (.95, 0), (.95, .10), (.35, .10)], WOOD, 9.0, .9, 8.9, 16, rz=1.35); turn([(.40, 0), (.62, .02), (.62, .55), (.40, .57)], '#2b2b29', 9.0, .9, 8.9, 14, rz=1.35, ry=0)
with at(-3.0, .36, 8.9, .15): box(.5, 1.15, .4, '#6b7255', ch=.04); box(.36, .3, .03, '#21342b', 0, .72, .21, ch=.005)
for i in range(5): box(.9, .03, .16, '#e8dcb8', 0, .355, 7.0 + i * .62, ch=.005)

patterns(f'{out}/patterns.webp'); finish(out, 'iran-hq'); studio(); n = 24 if len(sys.argv) > 2 else 64
shot(f'{out}/hq-front.png', (21, 15, 33), (0, 5.0, 0), 40, 1280, 960, n); shot(f'{out}/hq-close.png', (-6, 5.5, 21), (-1.6, 4.8, 5), 34, 1100, 900, n); shot(f'{out}/hq-top.png', (-12, 34, 28), (0, 4, -1), 44, 1100, 900, n)
sys.stdout.flush(); os._exit(0)
