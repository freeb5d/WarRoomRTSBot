"""Every building of one army, from the designs in designs.json: each simple part becomes a detailed one.
python art/units/bases.py out <army> [type ...]"""
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import blocks
from blocks import *
from kit import ell
from mathutils.geometry import tessellate_polygon
from PIL import Image
out, army, only = sys.argv[1], sys.argv[2], sys.argv[3:]; os.makedirs(out, exist_ok=True); bpy.ops.wm.read_factory_settings(use_empty=True)
D = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'designs.json')))[army]; TEAM = D['color']; pi = math.pi
# ---------- what each colour of the design is made of: (surface, new colour) ----------
MAT = dict(
    iran={'#7f6b52': (ROCK, '#9a8263'), '#6b5a46': (ROCK, '#8b7355'), '#a8623c': (BRICK, '#ad7049'), '#8a4c30': (BRICK, '#8f5638'), '#cdb184': (GRAIN, '#d8c092'), '#1f4a86': (TILE, '#ffffff'), '#8e7652': (PAVE, '#b89f76'), '#a39172': (PAVE, '#c4ab7f'), '#7d7668': (CONC, '#a89a80'), '#1d959c': (0, '#159a9c'), '#57544e': (GRAIN, '#6b6760'), '#bfa176': (GRAIN, '#c9ad7e')},
    usa={'#aab0b2': (RIB, '#b4babc'), '#7f898e': (RIB, '#87929a'), '#d2d4cf': (GRAIN, '#dcded8'), '#8d8f8b': (CONC, '#a2a49e'), '#777a78': (GRAIN, '#7d807d'), '#a8926c': (GRAIN, '#b59c70'), '#8a8168': (GRAIN, '#978d72'), '#4b4e50': (GRAIN, '#5b5e60'), '#b8a27c': (RIB, '#c2ab82'), '#8d7a58': (GRAIN, '#8d7a58')},
    china={'#a39d90': (CONC, '#b0aa9c'), '#827d74': (CONC, '#8f897e'), '#bcae95': (BRICK, '#c6b89d'), '#47685f': (ROOF, '#4c776b'), '#33504a': (ROOF, '#385b53'), '#a83a2b': (GRAIN, '#b03c2b'), '#98948a': (PAVE, '#aaa598'), '#8b877c': (PAVE, '#a19c8f'), '#8f8a7d': (GRAIN, '#9b9587'), '#55565a': (GRAIN, '#626367'), '#d3cfc3': (GRAIN, '#dcd8cb'), '#b8b4aa': (CONC, '#c0bcb1'), '#5f6b5c': (GRAIN, '#647358')},
    russia={'#99958a': (CONC, '#aaa699'), '#77756e': (CONC, '#8a877e'), '#aaa698': (CONC, '#b8b4a5'), '#7d4433': (BRICK, '#8f5040'), '#8c5235': (GRAIN, '#8c5235'), '#4a5259': (RIB, '#59636b'), '#5d5d5a': (GRAIN, '#73736e'), '#6e5438': (WOOD, '#7f6242'), '#6e5a44': (WOOD, '#836a4f'), '#55473a': (WOOD, '#67564a'), '#75705f': (GRAIN, '#857f6c'), '#63635f': (GRAIN, '#6f6f6b'), '#72716b': (CONC, '#8b8a83'), '#6a6a48': (GRAIN, '#74744c'), '#716c4c': (GRAIN, '#7b754f'), '#6b4a3a': (RIB, '#7f5745')},
    israel={'#c6b591': (STONE, '#d3c19b'), '#a8936c': (STONE, '#b8a27a'), '#d8cba9': (STONE, '#e0d3b0'), '#cfcabd': (GRAIN, '#dedacd'), '#9d9585': (PAVE, '#b3aa98'), '#8d8575': (PAVE, '#a89f8c'), '#94866c': (PAVE, '#a89a7e'), '#8f7f62': (GRAIN, '#a08f6f'), '#5a5a58': (GRAIN, '#676765'), '#7a5a38': (WOOD, '#8a6843')},
    ukraine={'#6f5d42': (GRAIN, '#7a684a'), '#7f6c4d': (GRAIN, '#8a7654'), '#66693c': (GRAIN, '#6e7240'), '#59663d': (RIB, '#65754a'), '#6f7a4b': (RIB, '#76824f'), '#8d9799': (RIB, '#9aa4a6'), '#737d80': (RIB, '#7f8a8d'), '#92553a': (RIB, '#9b5b3e'), '#7a4630': (GRAIN, '#7f4a33'), '#b1b7b6': (RIB, '#bcc2c1'), '#7d5f3c': (WOOD, '#8d6c45'), '#908d84': (CONC, '#a19e94'), '#4f6a58': (GRAIN, '#547460'), '#6d7466': (WOOD, '#7a8272'), '#5f5e59': (GRAIN, '#6c6b66'), '#77694c': (GRAIN, '#847555'), '#7f8a7a': (RIB, '#8a9584')})[army]
FRAME = dict(iran='#5b3d24', usa='#eceee8', china='#8f2f22', russia='#5a5f60', israel='#e8e3d4', ukraine='#7d5f3c')[army]
DUST = dict(iran='#b1976a', usa='#a39a82', china='#9f9886', russia='#807c70', israel='#b8a783', ukraine='#6f5f45')[army]
PANE = ['#2f5872', '#3d6d86', '#274a60', '#4f8093', '#35606f']; STEEL, BLACK, GOLD = '#5f6765', '#171615', '#c99a35'
GLASS = {'#2d5a80', '#33505a', '#3d4d52', '#27414a', '#40545a', '#8fa3a0', '#7f97a0', '#b99a55', '#2e4a52', '#79a9b8', '#26343d'}; DARKS = {'#1f1c1a', '#23292e', '#211f1e', '#1e1f21', '#262a2e', '#1f1f1d', '#141212'}; GLOWS = {'#6ff0ff', '#8fdcff', '#6cc6ff', '#ffe9a8', '#bfe3ff', '#ffd68a', '#ffcf8a', '#ff9a2e'}; SOLAR = {'#1f3a66', '#22395c'}
WALLS = (BRICK, STONE, CONC, RIB, WOOD)
def look(c, small=False):
    if c in GLOWS: return 0, lin(c) * 1.25
    if c in MAT:
        k, n = MAT[c]
        if small and k in (PAVE, TILE, BRICK, STONE, CONC, ROOF): return (GRAIN if k != TILE else 0), lin('#1f4a86' if k == TILE else n)
        return k, lin(n)
    return GRAIN, lin(c)
shade = lambda c, f: np.clip((lin(c) if isinstance(c, str) else c) * f, 0, 1)
@contextlib.contextmanager
def mat(m):
    R, t = stack[-1]; m = np.array(m, float).reshape(3, 4); stack.append((R @ m[:, :3], t + R @ m[:, 3])); yield; stack.pop()
def world(p=(0, 0, 0)): R, t = stack[-1]; return R @ np.array(p, float) + t
upright = lambda: stack[-1][0][1, 1] > .98
bx = lambda w, h, d, c, x=0, y=0, z=0, k=GRAIN, **o: box(w, h, d, c, x, y, z, k, **{'ch': .02, 'cell': 9, **o})

# ---------- walls with openings ----------
def window(w, h, base):
    lit = base == '#b99a55'; nx, ny = max(1, round(w / 1.05)), max(1, round(h / 1.3)); f = .09 if min(w, h) < 1.2 else .12
    for s in (-1, 1): bx(f, h + f, .20, FRAME, s * w / 2, -h / 2 - f / 2); 
    bx(w + f, f, .20, FRAME, 0, h / 2 - f / 2); bx(w + .3, .10, .34, FRAME, 0, -h / 2 - .10, .05)
    if army in ('iran', 'russia', 'china') and w > .8: bx(w + .34, .16, .24, shade(FRAME, 1.25), 0, h / 2 + .05, .03)
    for i in range(nx):
        for j in range(ny): bx(w / nx - .05, h / ny - .05, .03, shade('#d9a94e' if lit else PANE[rnd.integers(5)], rnd.uniform(.8, 1.2)), (i + .5) * w / nx - w / 2, j * h / ny - h / 2 + .025, .035, k=0, ch=0, var=0)
    for i in range(1, nx): bx(.05, h, .11, FRAME, i * w / nx - w / 2, -h / 2)
    for j in range(1, ny): bx(w, .05, .11, FRAME, 0, j * h / ny - h / 2)
def door(w, h):
    leaf = dict(iran='#4f6a62', usa='#6d7a80', china='#7c2d22', russia='#55605a', israel='#5d6a70', ukraine='#6a5237')[army]
    for s in (-1, 1): bx(.14, h + .1, .24, FRAME, s * w / 2, -h / 2)
    bx(w + .34, .16, .28, FRAME, 0, h / 2); bx(w - .12, h, .08, leaf, 0, -h / 2, .05, k=WOOD if army == 'ukraine' else GRAIN)
    for y in (.12, .55): bx(w * .62, h * .34, .05, shade(leaf, .78), 0, -h / 2 + h * y * .95, .09)
    bx(.05, .32, .10, '#c9c6b8', w * .33, -.15, .12); bx(w + .5, .10, .7, shade('#8d8a80', 1), 0, -h / 2 - .06, .3)
    drum(.13, .12, '#fff0c0', 0, h / 2 + .30, .12, 8, k=0); bx(.34, .06, .30, STEEL, 0, h / 2 + .42, .12)
def gate(w, h, up=.40):
    """big sectional door, part open, with a hall behind it"""
    f = lambda u, v: np.stack([(u - .5) * w, (v - .5) * h, 0 * u + .01], -1); p = sheet(f, 9, 7, '#ffffff', GRAIN); v = np.repeat(np.linspace(0, 1, 7), 9); u = np.tile(np.linspace(-1, 1, 9), 7); p[2][:] = lin('#6b6355')[None] * (.85 * np.exp(-v * 7) * (1 - .4 * u * u) + .06)[:, None]
    n = max(2, round(h * (1 - up) / .55)); y0 = -h / 2 + h * up; e = h * (1 - up) / n; c = dict(iran='#7f8a86', usa='#a3adb1', china='#7d8580', russia='#66706d', israel='#c9c6b9', ukraine='#6f7a62')[army]
    for i in range(n): bx(w, e - .05, .12, shade(c, 1 - .05 * (i % 2)), 0, y0 + i * e, .07, k=RIB, ch=.03)
    m = max(2, round(w / 1.7))
    for i in range(m): bx(.8, .26, .03, shade(PANE[i % 5], 1.1), (i + .5) * w / m - w / 2, y0 + e * 1.25, .135, k=0, ch=0)
    for i in range(int(w / .5)): bx(.5, .20, .05, GOLD if i % 2 else BLACK, -w / 2 + .25 + i * .5, y0 - .02, .12, ch=0)
    for s in (-1, 1): bx(.16, h, .3, '#4b5250', s * (w / 2 - .05), -h / 2, .02); bx(.10, .9, .12, GOLD, s * (w / 2 - .06), -h / 2, .16)
    for i in range(rnd.integers(2, 4)): s = rnd.uniform(.5, .8); bx(s, s * .8, .10, ('#6f6a42', '#7a5a38', '#5f6d70')[i % 3], rnd.uniform(-.36, .36) * w, -h / 2, .02)
    for i in range(3): bx(w * .16, .06, .04, '#fff2cc', (i - 1) * w * .3, y0 - .20, .02, k=0, ch=0)
def bars(w, h):
    bx(w, h, .03, BLACK, 0, -h / 2, .0, k=0, ch=0)
    for s in (-1, 1): bx(.08, h + .16, .16, FRAME, s * (w / 2 + .02), -h / 2 - .08)
    for y in (-h / 2 - .08, h / 2): bx(w + .1, .08, .16, FRAME, 0, y)
    if w > h * 2 or army in ('usa', 'israel', 'ukraine'):
        n = max(2, int(h / .22)); [bx(w, .07, .10, shade(STEEL, 1.1), 0, -h / 2 + (i + .5) * h / n - .03, .06, rx=.5, ch=0) for i in range(n)]
    else: n = max(2, int(w / .26)); [bx(.05, h, .06, STEEL, -w / 2 + (i + .5) * w / n, -h / 2, .05, ch=0) for i in range(n)]
def solar(w, h):
    bx(w, h, .03, '#1d3d70', 0, -h / 2, 0, k=0, ch=0); nx, ny = max(2, round(w / .5)), max(2, round(h / .5))
    for i in range(nx):
        for j in range(ny): e = lambda u, v, i=i, j=j: np.stack([-w / 2 + (i + .06 + .88 * u) * w / nx, -h / 2 + (j + .06 + .88 * v) * h / ny, 0 * u + .035], -1); sheet(e, 2, 2, shade('#1c3f7a', rnd.uniform(.8, 1.35)), 0)
    for s in (-1, 1): bx(.06, h, .08, '#c9ccc9', s * w / 2, -h / 2); bx(w, .06, .08, '#c9ccc9', 0, s * h / 2 - .03)
def grid(w, h):
    bx(w, h, .02, BLACK, 0, -h / 2, 0, k=0, ch=0); n = max(2, int(w / .35)); [bx(.07, h, .08, STEEL, -w / 2 + (i + .5) * w / n, -h / 2, .02, ch=0) for i in range(n)]; [bx(.10, h + .1, .12, STEEL, s * w / 2, -h / 2 - .05) for s in (-1, 1)]
def Q(w, h, c, x, y, z, face='z', spin=0, lift=.06):
    if army == 'iran' and spin and w < 1: return                     # painted diamonds: the tiles have their own pattern
    ry = {'z': 0, '-z': pi, 'x': pi / 2, '-x': -pi / 2, 'y': 0}[face]
    with at(x, y, z, ry, -pi / 2 if face == 'y' else 0):
        if c in SOLAR: return solar(w, h)
        if face == 'y':
            if c in DARKS and w > .6 and world()[1] > 1: return grid(w, h)
            if min(w, h) < .16: return
            k, n = look(c, True); f = lambda u, v: np.stack([(u - .5) * w, (v - .5) * h, 0 * u + max(lift, .06)], -1); return sheet(f, 1 + max(1, int(w / 2.5)), 1 + max(1, int(h / 2.5)), n, GRAIN)
        foot = world((0, -h / 2, 0))[1]
        if c in GLASS: return window(w, h, c)
        if c in DARKS:
            if h >= 1.8 and w >= 2.5: return gate(w, h)
            if h >= 1.8 and w >= .8 and foot < 3.4: return door(w, h)
            return bars(w, h)
        k, n = look(c, w < 1.4 and h < 1.4)
        if k == TILE: sheet(lambda u, v: np.stack([(u - .5) * w, (v - .5) * h, 0 * u + .06], -1), 2, 2, n, TILE); [bx(w + .1, .09, .14, '#159a9c', 0, s * h / 2 - .045, .02) for s in (-1, 1)]; return
        if min(w, h) < .16: return bx(w, h, .05, n, 0, -h / 2, .02, ch=0)
        bx(w, h, .07, n, 0, -h / 2, .02, k=k if k in (RIB, WOOD) else GRAIN)
        if w > 1.6 and h < 1.4 and c == TEAM: [bx(w + .1, .05, .12, '#dcd8c9', 0, s * h / 2 - .025, .02) for s in (-1, 1)]

def facade(w, h, d, c, k, x, y, z, ry):
    """what a real wall has besides its surface"""
    n = lin(c) if isinstance(c, str) else c; low = world((x, y, z))[1] < 1.2; t = .07
    with at(x, y, z, ry):
        if low: bx(w + 2 * t, .5, d + 2 * t, shade(n, .74), k=GRAIN if k in (RIB, WOOD, BRICK) else k, ch=.05, cell=2.2)
        bx(w + .10, .16, d + .10, shade(n, 1.12), 0, h - .5, 0, ch=.03, cell=3)
        for a, L, o in ((0, w, d), (pi / 2, d, w), (pi, w, d), (-pi / 2, d, w)):
            with at(ry=a):
                e = L / 2 - .34; f = o / 2
                if L < 3: continue
                if k in (CONC, RIB) and L > 5:
                    m = max(2, round(L / 3.4))
                    for i in (0, m): bx(.34, h - .05, .16, shade(n, .90), (i / m - .5) * (L - .3), 0, f, k=GRAIN)
                s = 1 if a in (0, -pi / 2) else -1
                pipe([(s * e, .1, f + .13), (s * e, h - .3, f + .13)], .06, '#8a8f8a', 6); [bx(.2, .05, .16, STEEL, s * e, q * h, f + .08, ch=0) for q in (.25, .7)]
                if a and h > 3 and rnd.random() < .7: bx(.5, .7, .22, '#8b928d', -s * (e - .5), h * .38, f + .10); pipe([(-s * (e - .5), h * .38 + .7, f + .08), (-s * (e - .5), h - .4, f + .08)], .035, STEEL, 5); bx(.12, .12, .03, '#e2a52f', -s * (e - .5), h * .38 + .34, f + .21, ch=0)

def B(w, h, d, c, x=0, y=0, z=0, ry=0):
    k, n = look(c, max(w, d) < 1.2 or h < .16); mn = min(w, h, d); flat = h < .5 and min(w, d) > 1
    if c in GLASS and h > .4 and min(w, d) > 1.2: # a glazed storey
        bx(w - .16, h, d - .16, '#203440', x, y, z, k=0, ry=ry)
        for a, L, o in ((0, w, d), (pi / 2, d, w), (pi, w, d), (-pi / 2, d, w)):
            with at(x, y + h / 2, z, ry + a):
                with at(0, 0, o / 2 - .12): window(L - .2, h - .1, c)
        return
    if c in DARKS and mn > .5 and max(w, d) > 1.4: n = lin('#3a3d3e')
    if k == RIB and flat: k = GRAIN if h < .3 else k
    box(w, h, d, n, x, y, z, k, ch=min(.09, mn * .16), ry=ry, cell=1.9)
    if h > 2.4 and min(w, d) > 2.4 and k in WALLS and upright(): facade(w, h, d, n, k, x, y, z, ry)
    if flat and min(w, d) > 3.5 and world((x, y, z))[1] > 2.4: # kerb round a flat roof
        with at(x, y + h, z, ry):
            for a, L, o in ((0, w, d), (pi / 2, d, w), (pi, w, d), (-pi / 2, d, w)):
                with at(ry=a): bx(L - .02, .26, .20, shade(n, 1.06), 0, -.02, o / 2 - .12, ch=.04, cell=3)
    if c == '#c0862c' or (max(w, d) > 5 and mn > .35 and mn < 1.3 and c in ('#c98a22', '#e0b22c', '#c9a227', '#a83a2b', '#d2d4cf') and world((x, y, z))[1] > 3 and h < 1.3): # girder: flanges and stiffeners
        with at(x, y, z, ry + (0 if w > d else pi / 2)):
            L, q = max(w, d), min(w, d); [bx(L, .10, q + .22, shade(n, .85), 0, e, 0, cell=4) for e in (-.04, h - .06)]; m = int(L / 1.1); [bx(.07, h, q + .14, shade(n, .9), (i + .5) * L / m - L / 2, 0, 0, ch=0) for i in range(m)]
def W(w, h, d, tw, td, c, x=0, y=0, z=0, ry=0, shift=0):
    k, n = look(c, max(w, d) < 1.6); box(w, h, d, n, x, y, z, k, ch=min(.10, min(w, h, d) * .16), top=(max(tw / w, .004), max(td / d, .004)), ry=ry, off=(0, shift), cell=1.7)
def round_n(r): return int(np.clip(10 + r * 6, 8, 32)) // 2 * 2
def C(rt, rb, h, c, x=0, y=0, z=0, sides=10):
    r = max(rt, rb); k, n = look(c, r < .8 or h < .3); N = round_n(r)
    if army == 'iran' and c == '#1d959c' and r > 2: k, n = TILE, lin('#ffffff')
    if c in DARKS and h < .15: return turn([(0, h), (r * .98, h), (r, h - .02), (r, 0)], '#0d0d0d', x, y, z, N)
    b = min(.07, h * .2, r * .25); m = max(1, int(h / 2.2)); side = [(rb + (rt - rb) * t, h * t) for t in np.linspace(0, 1, m + 1)]; side[0] = (rb - (b if rb > .1 else 0), 0); side.insert(1, (rb, b)); side[-1] = (rt, h - b); 
    turn([(0, 0)] + side + ([(max(rt - b, 0), h), (0, h)] if rt > .02 else [(0, h)]), n, x, y, z, N, k=k)
    if r > 1.6 and h > 2.6 and k in (CONC, BRICK, GRAIN): # a shaft: bands, bolts, ladder
        for t in (.3, .62, .93): q = rb + (rt - rb) * t; turn([(q, 0), (q + .08, .03), (q + .08, .2), (q, .23)], shade(n, .85), x, y + h * t, z, N, k=GRAIN)
    elif .25 < r < 1.6 and h > 6: # chimney or mast tube
        for t in np.arange(.12, .95, .16): q = rb + (rt - rb) * t; turn([(q, 0), (q + .07, .03), (q + .07, .15), (q, .18)], '#5b5f5d', x, y + h * t, z, N)
        with at(x, y, z, .8): ladder(0, .4, h * .93, rb + .12)
    elif r > .8 and .8 < h < 3 and k == GRAIN and c in ('#565f64', '#5c6462', '#59625f', '#4f575c', '#5c666c'): # machine base: bolts
        [bx(.14, .10, .14, '#8d9490', x + math.cos(a) * (rt - .18), y + h, z + math.sin(a) * (rt - .18), ch=.02) for a in np.linspace(0, 2 * pi, 13)[:-1]]
def H(r, l, c, x, y, z, axis='x', sides=10, r2=None):
    r2 = r if r2 is None else r2; R_ = max(r, r2); k, n = look(c, True); N = round_n(R_ * 1.4)
    with at(x, y, z, 0, pi / 2 if axis == 'z' else 0, -pi / 2 if axis == 'x' else 0):
        if R_ > .75 and l > 2.2 and abs(r - r2) < .05: # tank
            e = R_ * .34; t = np.linspace(0, 1, 5); cap = [(R_ * math.sin(a * pi / 2), e * (1 - math.cos(a * pi / 2))) for a in t]; turn([(a, b - l / 2) for a, b in cap] + [(a, l / 2 - b) for a, b in cap[::-1]], n, n=N, k=GRAIN)
            for q in (-.28, 0, .28): turn([(R_, 0), (R_ + .05, .02), (R_ + .05, .14), (R_, .16)], shade(n, .72), y=q * l, n=N)
            drum(.24, R_ * .3 + .1, STEEL, *(np.array([0, 0, 0])), 10) if False else None
        elif R_ < .55 and l > 2.8 and R_ - min(r, r2) < .05 and army != 'ukraine' or c in ('#43494b', '#454b48', '#50574f', '#2f3130', '#3c423f', '#62696a'): # barrel: bore and collars
            turn([(0, -l / 2), (r2, -l / 2), (r, l / 2), (r * .62, l / 2), (r * .6, l / 2 - r)], n, n=max(12, N), k=GRAIN); drum(r * .6, .03, '#0b0b0b', y=l / 2 - r, n=10, c=.001)
            for q in (-.1, .22): turn([(r, 0), (r * 1.16, .03), (r * 1.16, .22), (r, .25)], shade(n, .8), y=q * l, n=max(12, N))
        else:
            b = min(.05, l * .2, R_ * .3); turn([(0, -l / 2), (max(r2 - b, 0), -l / 2), (r2, -l / 2 + b), (r, l / 2 - b), (max(r - b, 0), l / 2), (0, l / 2)], n, n=N, k=k)
            if c in DARKS and .3 < R_ < .8 and l < 3.2: [turn([(R_ * .55, 0), (R_ * .5, .04), (0, .05)] if s > 0 else [(0, -.05), (R_ * .5, -.04), (R_ * .55, 0)], '#8a8f8a', y=s * l / 2, n=12) for s in (-1, 1)]
def R(a, b, r, c, sides=4): k, n = look(c, True); rod(a, b, r, n, 6 if r < .12 else 8 if r < .25 else 12, k)
def poly(pts, h, col, k, taper=1, hole=None, cell=2.2):
    """outline [[x, z]...] raised by h, bevelled upper edge; the upper end is scaled by taper"""
    P = np.array(pts, float); P = P[np.r_[True, np.linalg.norm(np.diff(P, axis=0), axis=1) > 1e-4]]; P = P[:-1] if np.linalg.norm(P[0] - P[-1]) < 1e-4 else P
    area = .5 * np.sum(P[:, 0] * np.roll(P[:, 1], -1) - np.roll(P[:, 0], -1) * P[:, 1]); P = P if area > 0 else P[::-1]; n = len(P); e = np.roll(P, -1, 0) - P; L = np.linalg.norm(e, axis=1); o = np.stack([e[:, 1], -e[:, 0]], 1) / L[:, None]; op = np.roll(o, 1, 0); bis = o + op; bis /= np.maximum((bis * o).sum(1), .35)[:, None]
    ch = min(.08, h * .25, L.min() * .3) if h > .13 else 0; T = P * taper; Tin = T - bis * ch; y = np.linspace(0, h - ch, max(2, int(h / cell) + 2))
    for i in range(n):
        j = (i + 1) % n; m = max(2, int(L[i] / cell) + 2); u = np.linspace(0, 1, m); same = lambda q: o[q] @ o[i] > .85
        ni, nj = [(o[i] + o[q]) / np.linalg.norm(o[i] + o[q]) if same(q) else o[i] for q in ((i - 1) % n, j)]; V, N = [], []
        for yy in y: t = yy / h; a, b = P[i] + (T[i] - P[i]) * t, P[j] + (T[j] - P[j]) * t; q = a + (b - a) * u[:, None]; nn = ni + (nj - ni) * u[:, None]; V.append(np.c_[q[:, 0], np.full(m, yy), q[:, 1]]); N.append(np.c_[nn[:, 0], np.full(m, (1 - taper) * .5 * L.mean() / h * .3), nn[:, 1]])
        if ch: q = Tin[i] + (Tin[j] - Tin[i]) * u[:, None]; V.append(np.c_[q[:, 0], np.full(m, h), q[:, 1]]); nn = ni + (nj - ni) * u[:, None]; N.append(np.c_[nn[:, 0], np.full(m, 1.), nn[:, 1]])
        V, N = np.concatenate(V), np.concatenate(N); N /= np.linalg.norm(N, axis=1, keepdims=True); r = len(V) // m; q = (np.arange(r - 1)[:, None] * m + np.arange(m - 1)).ravel(); emit(V, N, np.concatenate([np.stack([q, q + 1, q + m + 1], 1), np.stack([q, q + m + 1, q + m], 1)]), col, k, .03)
    for yy, S, s in ((h, Tin, 1), (0, P, -1)):
        I = np.array(tessellate_polygon([[Vector((*p, 0)) for p in S]])); V = np.c_[S[:, 0], np.full(n, yy), S[:, 1]]; N = np.tile([0., s, 0.], (n, 1))
        if s > 0 and np.ptp(S, axis=0).max() > 5: # finer on top, for shadows and dust
            for _ in range(3 if np.ptp(S, axis=0).max() > 12 else 2): a, b, c = V[I[:, 0]], V[I[:, 1]], V[I[:, 2]]; g = len(V); m = len(I); V = np.concatenate([V, (a + b) / 2, (b + c) / 2, (c + a) / 2]); q = np.arange(m); ab, bc, ca = g + q, g + m + q, g + 2 * m + q; I = np.concatenate([np.stack(t, 1) for t in ((I[:, 0], ab, ca), (ab, I[:, 1], bc), (ca, bc, I[:, 2]), (ab, bc, ca))]); 
            V, inv = np.unique(V.round(4), axis=0, return_inverse=True); I = inv.ravel()[I]; N = np.tile([0., s, 0.], (len(V), 1))
        emit(V, N, I, col, k, .03)
def F(pts, h, c, x=0, y=0, z=0, t=1):
    k, n = look(c, h < .16 or np.ptp(np.array(pts), axis=0).max() < 1.6); glass = c in GLASS
    with at(x, y, z): poly(pts, h, lin('#2c4c5e') if glass else n, 0 if glass else k, t)
    if glass and h > .7: # mullions and a sill on every side
        P = np.array(pts, float)
        for a, b in zip(P, np.roll(P, -1, 0)):
            L = np.linalg.norm(b - a); m = max(1, round(L / 1.0))
            for i in range(m + (L > .6)): q = a + (b - a) * i / m; r = lambda s: (x + q[0] * s, z + q[1] * s); p, u = r(1.004), r(1.004 * t); rod((p[0], y, p[1]), (u[0], y + h, u[1]), .06, FRAME, 5)
            for f in (.02, .5, .97): s = 1.004 * (1 + (t - 1) * f); rod((x + a[0] * s, y + h * f, z + a[1] * s), (x + b[0] * s, y + h * f, z + b[1] * s), .05, FRAME, 5)
def P(pts, d, c, x=0, y=0, z=0, ry=0, hole=None):
    k, n = look(c, d < .5 and np.ptp(np.array(pts), axis=0).max() < 3); 
    with at(x, y, z, ry):
        if c in DARKS and d < .3: # painted arch: a lattice window
            q = np.array(pts); w, h = np.ptp(q[:, 0]), np.ptp(q[:, 1]); poly_z(pts, .05, lin('#0f0d0b'), 0); return [bx(.05, h * .94, .06, FRAME, i * .26, 0, .06, ch=0) for i in range(-int(w / .56), int(w / .56) + 1)] and [bx(w * .8, .05, .06, FRAME, 0, .3 + j * .4, .07, ch=0) for j in range(int(h * .8 / .4))]
        poly_z(pts, d, n, k)
def poly_z(pts, d, n, k):
    with at(0, 0, -d / 2, 0, pi / 2): poly([[a, -b] for a, b in pts], d, n, k)
def S(r, c, x, y, z, ws=10, hs=4, squash=1): k, n = look(c, True); t = np.linspace(0, pi / 2, 7); turn(np.stack([r * np.cos(t), r * squash * np.sin(t)], 1), n, x, y, z, round_n(r), k=k, round_=True)
def ball_(r, c, x, y, z, detail=1):
    k, n = look(c, True); ball(r, n, x, y, z, round_n(r))
    if r > 1.2: # radome panels
        for i in range(10): q = np.linspace(-1.2, pi / 2, 9); an = i * pi / 5; sweep(np.stack([x + (r + .015) * np.cos(q) * math.cos(an), y + (r + .015) * np.sin(q), z + (r + .015) * np.cos(q) * math.sin(an)], 1), rect(.05, .05), shade(n, .75), up=(math.sin(an) + .01, 0, -math.cos(an)))
def stain(r, x, y, z, c): k, n = look(c, True); a = np.arange(14) / 14 * 2 * pi; q = r * (1 + .22 * np.sin(a * 3 + x) + .12 * np.sin(a * 5 + z)); V = np.c_[np.r_[0, q * np.cos(a)], np.zeros(15), np.r_[0, q * .75 * np.sin(a)]] + [x, y, z]; emit(V, np.tile([0, 1., 0], (15, 1)), np.array([[0, i + 1, (i + 1) % 14 + 1] for i in range(14)]), shade(n, .62), GRAIN, .06)
def disc(r, c): k, n = look(c, True); drum(r, .03, n, n=round_n(r), rx=pi / 2, k=0, c=.005)
def lathe(p, c): k, n = look(c); q = np.array(p); t = np.arange(len(q)); e = np.linspace(0, len(q) - 1, len(q) * 3 - 2); turn(np.stack([np.interp(e, t, q[:, 0]), np.interp(e, t, q[:, 1])], 1), n, n=40, k=k, round_=True)
def tri(v, c): V = np.array(v).reshape(-1, 3); I = np.arange(len(V)).reshape(-1, 3); n = np.cross(V[I[:, 1]] - V[I[:, 0]], V[I[:, 2]] - V[I[:, 0]]); n /= np.linalg.norm(n, axis=1, keepdims=True); k, col = look(c, True); emit(V, np.repeat(n, 3, 0), I, col, GRAIN)

# ---------- things with a shape of their own ----------
def mound(rx, h, rz, c, x, z, seed=1, n=10, prof=None):
    prof = prof or [[1, 0], [.86, .5], [.55, .85], [.2, 1]]; s = np.array([p[0] for p in prof] + [0]); yv = np.array([p[1] for p in prof] + [1.12]); k, col = look(c); stone = k == ROCK; coal = c == '#26262a'; m = min(rx, rz)
    def f(p):
        q = p - np.array([x, 0, z], F32); w = .10 * m * wob(q, 1.6 / m, seed) + (.05 * m * wob(q, 4.5 / m, seed + 3) if stone else .015 * m * wob(q, 5 / m, seed + 3)); t = q[:, 1] / h; rad = np.interp(t, yv, s); d = (np.hypot(q[:, 0] / rx, q[:, 2] / rz) - rad) * m * .75 + w
        if stone: l = q[:, 1] / 1.1 + .4 * wob(q, .3, seed); l = np.abs(l - np.round(l)) * 2; d = d + .3 * l * l
        elif coal: d = d - .10 * wob(q, 4, seed)
        return np.maximum(np.maximum(d, q[:, 1] - h * 1.04), -.3 - q[:, 1])
    a = lin(c if coal else MAT.get(c, (0, c))[1])
    def paint(V, g): t = smooth(.1, .85, g[:, 1] + .25 * wob(V, .8))[:, None]; b = (.5 + .5 * np.sin(V[:, 1] * 3.3 + 2 * wob(V, .25)))[:, None]; return np.clip(a * (.72 + .2 * b) * (1 - t) + a * 1.15 * t, 0, 1)
    size = max(rx, rz, h); rock(f, (x - rx * 1.25, -.5, z - rz * 1.25), (x + rx * 1.25, h * 1.15, z + rz * 1.25), max(.09, size / 38), int(np.clip(260 * m + 200, 350, 2600)), paint, ROCK if stone else GRAIN)
def pipes(pts, r, c, sides=6):
    k, n = look(c, True); q = np.array(pts, float); short = np.linalg.norm(np.diff(q, axis=0), axis=1).min(); pipe(pts, r, n, 12 if r > .2 else 8, min(.6, short * .4, r * 2.2 + .1))
    if r >= .15:
        for a, b in zip(q, q[1:]):
            L = np.linalg.norm(b - a); u = (b - a) / L
            for t in ([.5] if L < 4 else [.25, .5, .75]): p = a + u * L * t; rod(p - u * .07, p + u * .07, r * 1.3, shade(n, .75), 12)
def dish_(r, face, back, x, y, z, tilt=.6, yaw=0, sides=14, depth=.3, rim=None, sx=1, sy=1):
    fa, ba = look(face, True)[1], look(back, True)[1]; n = int(np.clip(16 + r * 5, 16, 40)); t = np.linspace(0, 1, 6 if r < 2 else 9)
    with at(x, y, z, yaw, -tilt):
        with mat([sx, 0, 0, 0, 0, sy, 0, 0, 0, 0, 1, 0]):
            i0 = len(parts); turn(np.concatenate([np.stack([r * t, r * depth * t * t], 1), [[r * 1.02, r * depth + .05]], np.stack([r * t, r * depth * t * t + .10], 1)[::-1]]), fa, n=n, rx=pi / 2, k=GRAIN if r > 2 else 0)
            if r > 2: # panels on the face, ribs and rings behind
                for i in range(16): a = i * pi / 8; q = np.linspace(.12, 1, 7); g = lambda o: np.stack([r * q * math.cos(a), r * q * math.sin(a), r * depth * q * q + o], 1); sweep(g(-.10), rect(.09, .26), ba, up=(-math.sin(a) + .01, math.cos(a), 0)); sweep(g(.11), rect(.03, .02), shade(fa, .72), up=(-math.sin(a) + .01, math.cos(a), 0))
                for q in (.45, .75, 1): a = np.linspace(0, 2 * pi, n + 1); sweep(np.stack([r * q * np.cos(a), r * q * np.sin(a), np.full(n + 1, r * depth * q * q - (.18 if q < 1 else 0))], 1), ring(.07, 6), ba, up=(0, 0, 1))
            if rim: a = np.linspace(0, 2 * pi, n + 1); sweep(np.stack([r * np.cos(a), r * np.sin(a), np.full(n + 1, r * depth + .06)], 1), ring(.07 + r * .018, 6), look(rim, True)[1], up=(0, 0, 1))
        for i in range(3): a = i * 2.094 + pi / 2; rod((math.cos(a) * r * .8 * sx, math.sin(a) * r * .8 * sy, r * depth * .6), (0, 0, r * .85), .03 + r * .012, ba, 6)
        turn([(.02, r * .76), (r * .09, r * .78), (r * .09, r * .94), (r * .05, r * .97), (0, r * .97)], '#44484a', n=12, rx=pi / 2); bx(r * .5, r * .5, r * .22, ba, 0, -r * .25, -r * .16, ch=.04)
        if r > 2: [rod((s * r * .22, -r * .2, -r * .1), (s * r * .55 * sx, r * .4 * sy, r * depth * .4 - .15), .06, ba, 6) for s in (-1, 1)]
def crates_(x, y, z, c='#7a6340', s=1):
    col = shade(MAT.get(c, (0, c))[1], 1.1); 
    for q, a, b, e, r in ((1.0, 0, 0, 0, .1), (.88, 1.9 * s, 0, .2, -.2), (.82, .7 * s, .98 * s, 0, .35)):
        with at(x + a, y + b, z + e, r):
            w = 1.55 * s * q; h = 1.0 * s * q; bx(w, h, w * .8, col, k=WOOD if c != '#6f7a5a' else GRAIN); [bx(.10, h + .05, w * .8 + .07, shade(col, .65), i * w * .36, -.0, 0) for i in (-1, 1)]; bx(w + .05, .10, w * .8 + .05, shade(col, .7), 0, h * .72, 0); [bx(.16, .10, .05, '#c9b36a', i * w * .2, h * .55, w * .42, ch=0) for i in (-1, 1)]
def drums_(n, c, x, y, z):
    for i in range(n): q = rnd.normal(0, .03, 2); barrel(x + (i % 3) * .74 + q[0], y, z + i // 3 * .74 + q[1], c if i % 3 else '#a5522a' if army == 'iran' else '#5b5148')
def lamp_(x, z, h=6, ry=0, c='#3f4346'): lamp(x, .28, z, h - .3, ry)
def ac_(x, y, z, c=None, s=1):
    with at(x, y, z):
        if s < 1:
            with mat([s, 0, 0, 0, 0, s, 0, 0, 0, 0, s, 0]): aircon(0, 0, 0)
        else: aircon(0, 0, 0, rnd.choice([0, pi / 2]))
def vent_(x, y, z, h=1.4, r=.45, c='#7b8083'): k, n = look(c or '#7b8083', True); turn([(r * 1.3, 0), (r * 1.3, .08), (r, .10), (r, h), (r * 1.1, h + .03), (r * 1.1, h + .08), (r * .9, h + .10)], n, x, y, z, 14); [bx(.05, .3, .05, STEEL, x + math.cos(a) * r * .9, y + h, z + math.sin(a) * r * .9, ch=0) for a in (0, 2.1, 4.2)]; turn([(r * 1.5, 0), (r * 1.55, .04), (r * .7, r * .55), (0, r * .75)], shade(n, 1.1), x, y + h + .25, z, 14)
def mast_(x, y, z, h, c='#54585a', arms=3):
    k, n = look(c, True); q = [(-1, -1), (1, -1), (1, 1), (-1, 1)]; w0 = max(.38, h * .07); m = max(3, round(h / 1.25)); W_ = lambda t: w0 * (1 - .75 * t); f = lambda e, t: (x + e[0] * W_(t), y + h * t, z + e[1] * W_(t))
    for i in range(m):
        a, b = i / m, (i + 1) / m; K = n if (i // 2) % 2 or army == 'ukraine' else shade('#b8402e' if i % 4 < 2 and army != 'israel' else '#c9c9c0', 1)
        for j in range(4): u, v = q[j], q[(j + 1) % 4]; rod(f(u, a), f(u, b), .045, K, 5); rod(f(u, a) if i % 2 else f(v, a), f(v, b) if i % 2 else f(u, b), .025, K, 4); rod(f(u, b), f(v, b), .025, K, 4)
    rod((x, y + h, z), (x, y + h + 1.2, z), .03, '#d8d8d0', 5); ball(.12, '#ff4a35', x, y + h + 1.25, z, 8)
    for i in range(arms): a = i * 2.2 + .4; t = .55 + i * .15; r = W_(t) + .3; p = (x + math.sin(a) * r, y + h * t, z + math.cos(a) * r); turn([(0, 0), (.34, .05), (.42, .20), (.38, .22), (0, .12)], '#e4e2d8', *p, 12, ry=a, rx=pi / 2); rod((x, p[1], z), p, .04, n, 5); bx(.16, 1.1, .12, '#d5d6d0', x - math.sin(a) * r, p[1] - .5, z - math.cos(a) * r)
def whip_(x, y, z, h, c=None): drum(.10, .3, '#2c2e2c', x, y, z, 8, c=.02); rod((x, y, z), (x, y + h, z), .04, '#2c2e2c', 5)
def barrier_(x, z, ry=0, c='#a5a299', l=2.6):
    with at(x, .22, z, ry):
        p = [(-.40, 0), (.40, 0), (.40, .16), (.17, .45), (.12, 1.0), (-.12, 1.0), (-.17, .45), (-.40, .16)]; sweep([(-l / 2, 0, 0), (0, 0, 0), (l / 2, 0, 0)], [(-a, b) for a, b in p], look(c)[1] if c in MAT else '#b0ada3', GRAIN, up=(0, 1, 0), smoothed=False)
        for i in range(4): bx(.34, .14, .02, GOLD if i % 2 else BLACK, (i - 1.5) * .36, .62, .155, ch=0)
def rail_(pts, c='#c9a227', h=1.1): blocks.rail(pts, h, look(c, True)[1])
def container_(c, x, y, z, ry=0, l=6):
    n = MAT.get(c, (0, c))[1]
    with at(x, y, z, ry):
        box(2.4, 2.4, l - .1, n, 0, .1, 0, RIB, ch=.03); e = shade(n, .8)
        for s in (-1, 1):
            for t in (-1, 1): bx(.17, 2.6, .17, e, s * 1.17, 0, t * (l / 2 - .08)); [bx(.22, .16, .24, shade(n, .55), s * 1.16, q, t * (l / 2 - .1)) for q in (0, 2.44)]
            [bx(.12, .15, l, e, s * 1.19, q, 0) for q in (0, 2.44)]; [bx(2.4, .15, .12, e, 0, q, s * (l / 2 - .06)) for q in (0, 2.44)]
        for i in (-.75, -.25, .25, .75): rod((i, .2, l / 2 + .02), (i, 2.4, l / 2 + .02), .025, '#c9c6b8', 5); bx(.30, .05, .05, '#c9c6b8', i + .1, 1.05, l / 2 + .03, ch=0)
        bx(.03, 2.3, .03, BLACK, 0, .15, l / 2 - .03, ch=0); [bx(.02, .3, .9, '#e6e2d6', s * 1.215, 1.75, l * .28, ch=0) for s in (-1, 1)]
def tyres_(x, y, z, n=3): [turn([(.32, 0), (.40, .02), (.60, .06), (.64, .14), (.64, .26), (.60, .34), (.40, .38), (.32, .40)], ('#2b2b2a', '#383735')[i % 2], x + rnd.normal(0, .05), y + i * .40, z + rnd.normal(0, .05), 16) for i in range(n)]
def truck_(c, x, z, ry=0, y=0):
    k, n = GRAIN, lin(MAT.get(c, (0, c))[1])
    with at(x, y, z, ry):
        for s in (-1, 1):
            bx(.16, .26, 6.2, '#2c2d2b', s * .42, .72, 0)
            for q, zz in enumerate((2.1, -1.0, -2.3)):
                with at(s * .98, .55, zz, 0, 0, -s * pi / 2): turn([(0, -.17), (.30, -.17), (.50, -.17), (.55, -.10), (.55, .12), (.50, .18), (.34, .18), (.30, .10), (.14, .10), (.12, .20), (0, .20)], '#262625', n=16); turn([(.14, .11), (.30, .11), (.31, .16), (.13, .15)], '#7f8478', n=12)
            bx(.36, .09, 1.35, shade(n, .8), s * 1.0, 1.15, 2.1); bx(.40, .42, .9, '#4b4f4a', s * .9, .62, .5); rod((s * 1.08, 1.9, 2.2), (s * 1.38, 2.1, 2.35), .02, BLACK, 5); bx(.05, .42, .26, BLACK, s * 1.38, 1.9, 2.38); drum(.13, .06, '#fff0c0', s * .82, 1.28, 3.16, 10, rx=pi / 2, k=0)
        box(2.1, .85, 1.0, n, 0, 1.0, 2.62, GRAIN, ch=.10, top=(.94, .9)); box(2.2, 1.0, 1.45, n, 0, 1.0, 1.55, GRAIN, ch=.06); box(2.15, .85, 1.4, n, 0, 2.0, 1.52, GRAIN, ch=.10, top=(.92, .84))
        bx(1.75, .52, .04, PANE[0], 0, 2.12, 2.17, k=0, rx=-.12); [bx(.04, .5, .85, PANE[1], s * 1.05, 2.12, 1.55, k=0) for s in (-1, 1)]; [bx(1.4, .05, .04, BLACK, 0, 1.15 + i * .11, 3.12, ch=0) for i in range(5)]; bx(2.3, .24, .18, shade(n, .55), 0, .72, 3.22); [bx(.04, .9, .7, shade(n, .86), s * 1.10, 1.06, 1.5) for s in (-1, 1)]
        bx(2.4, .16, 4.0, shade(n, .7), 0, 1.05, -1.25, k=WOOD); [bx(.08, .55, 4.0, n, s * 1.18, 1.15, -1.25) for s in (-1, 1)]; bx(2.4, .55, .08, n, 0, 1.15, -3.22)
        a = np.linspace(0, pi, 11); X = np.r_[1.16, 1.16 * np.sign(np.cos(a)) * np.abs(np.cos(a)) ** .45, -1.16]; Y = np.r_[1.65, 2.2 + .72 * np.sin(a) ** .8, 1.65]; m = len(X); tarp = shade(n, 1.12)
        g = lambda u, v: np.stack([np.interp(u, np.linspace(0, 1, m), X[::-1]), np.interp(u, np.linspace(0, 1, m), Y[::-1]) - .05 * np.sin(v * 4 * pi) ** 2, -3.2 + v * 3.9], -1); p = sheet(g, 27, 13, tarp, GRAIN); e = p[0]; emit(np.r_[e[:27], e[-27:]], np.r_[np.tile(stack[-1][0] @ [0, 0, -1.], (27, 1)), np.tile(stack[-1][0] @ [0, 0, 1.], (27, 1))], np.array([[o, o + i, o + i + 1] for o in (0, 27) for i in range(1, 26)]), shade(tarp, .75), GRAIN) if False else None
        poly_end = [(float(a), float(b)) for a, b in zip(X, Y)]
        for zz, q in ((-3.18, .55), (.68, .8)):
            with at(0, 0, zz): poly_z(poly_end, .04, shade(tarp, q), GRAIN)
def net(w, d, h, cols, x, y, z, nx=5, nz=4, sag=1.2, seed=3, cut=None):
    N_, M_ = nx * 3, nz * 3; u1 = (cut or nx) / nx; u, v = np.meshgrid(np.linspace(0, 1, N_ + 1), np.linspace(0, 1, M_ + 1)); p = np.stack([u * 0, 0 * u, 0 * u], -1); edge = np.minimum(np.minimum(u, 1 - u), np.minimum(v, 1 - v)); q = np.c_[u.ravel() * w, 0 * u.ravel(), v.ravel() * d].astype(F32)
    Y = h - sag * .8 * smooth(.16, 0, edge) - sag * (.30 + .30 * wob(q, 1.1, seed).reshape(u.shape)); X = (u - .5) * w * (1 + .02 * np.sin(v * 20)); Z = (v - .5) * d * (1 + .03 * np.sin(u * 17)); P_ = np.stack([X + x, Y + y, Z + z], -1); du, dv = np.gradient(P_, axis=1), np.gradient(P_, axis=0); n = np.cross(dv, du); n /= np.linalg.norm(n, axis=2, keepdims=True); L = N_ + 1
    j, i = np.mgrid[0:M_, 0:N_]; keep = (i < N_ * u1) & (rnd.random(i.shape) > .10); o = (j * L + i)[keep]; tint = np.array([lin(cc) for cc in cols])[(np.floor(2.4 + 2 * wob(q, 1.6, seed + 2)).astype(int)) % 4] * 1.15
    for s in (1, -1): emit(P_.reshape(-1, 3) - [0, .03 * (s < 0), 0], n.reshape(-1, 3) * s, np.concatenate([np.stack([o, o + 1, o + L + 1], 1), np.stack([o, o + L + 1, o + L], 1)]), '#ffffff', GRAIN, 0); parts[-1][2][:] = tint * (1 if s > 0 else .6)
    for k in range(0, L, 3):
        if k <= N_ * u1: sweep(P_[:, k] + [0, .02, 0], ring(.025, 4), '#3b3a2c', up=(1, 0, 0))
def tree(x, z, h=3, y=0):
    if h > 2.6: # date palm
        h *= 1.35; q = np.linspace(0, 1, 7); turn([(.24 - .08 * t + .03 * (i % 2), h * t) for i, t in enumerate(np.linspace(0, 1, 17))], '#8a6d4a', x, y, z, 10, k=GRAIN); turn([(0, 0), (.3, .15), (.22, .5), (0, .7)], '#6d5a35', x, y + h - .25, z, 10)
        for i in range(17):
            a = i * 2.4; up = .9 - (i % 4) * .34; L = 1.9 + .35 * (i % 3); r = q * L; c, s = math.cos(a), math.sin(a); yy = h + up * r - .42 * r * r
            for e in (-1, 1): wd = .30 * np.sin(np.clip(q * .92 + .08, 0, 1) * pi) ** .7; A = np.stack([x + c * r, y + yy, z + s * r], 1); Bp = A + np.stack([-s * wd * e, -.55 * wd, c * wd * e], 1); V = np.concatenate([A, Bp]); nn = np.tile([c * .2 - s * e * .4, .85, s * .2 + c * e * .4], (14, 1)); o = np.arange(6); I = np.concatenate([np.stack([o, o + 1, o + 8], 1), np.stack([o, o + 8, o + 7], 1)]); [emit(V, nn * g, I, ('#5f7f36', '#6f8f40', '#52702f')[i % 3], 0, .12) for g in (1, -1)]
    else: # clipped bush in a pot
        turn([(.28, 0), (.36, .5), (.40, .52), (.40, .6), (.3, .6), (0, .55)], '#b98a5e', x, y, z, 12); [ball(h * .26 * e, ('#5c7a38', '#6d8c44', '#4f6c31')[i], x + a * h, y + .6 + b * h, z + g * h, 10, var=.25) for i, (a, b, g, e) in enumerate(((0, .22, 0, 1.1), (.14, .32, .08, .8), (-.12, .36, -.06, .75)))]
def drone(x, y, z, s=1, ry=0, c='#3c4242'):
    with at(x, y, z, ry):
        box(.75 * s, .26 * s, 1.2 * s, c, 0, 0, 0, GRAIN, ch=.07); bx(.4 * s, .16 * s, .6 * s, '#5b6361', 0, .26 * s, 0); drum(.12 * s, .1, BLACK, 0, .02, .62 * s, 8, rx=pi / 2, c=.01)
        for i in range(4): a, b = (1.15 if i & 1 else -1.15) * s, (.85 if i & 2 else -.85) * s; rod((0, .14 * s, 0), (a, .16 * s, b), .05 * s, c, 6); drum(.13 * s, .24 * s, BLACK, a, .1 * s, b, 8, c=.01); [bx(1.1 * s, .02, .09 * s, '#b9bfbd', a, .36 * s, b, ry=i + e, ch=0) for e in (.3, .3 + pi / 2)]; rod((a * .5, 0, b * .5), (a * .55, -.18 * s, b * .55), .03, BLACK, 5)
def hip(w, d, h, x, y, z, k=.62):
    """broad tiled roof: slopes that flatten towards the eaves, corners that lift"""
    red, tile, dark = '#b03c2b', '#4c776b', '#335650'; tw, td = w - d * (1 - k), d * k; bx(w - .5, .35, d - .5, red, x, y, z, cell=3); lift = min(.55, .06 * min(w, d)); X0, Z0 = w / 2 + .15, d / 2 + .15
    with at(x, y + .32, z):
        for a, A0, A1, B0, B1 in ((0, X0, tw / 2, Z0, td / 2), (pi / 2, Z0, td / 2, X0, tw / 2), (pi, X0, tw / 2, Z0, td / 2), (-pi / 2, Z0, td / 2, X0, tw / 2)):
            with at(ry=a):
                f = lambda u, v, o=0: np.stack([(2 * u - 1) * (A0 + (A1 - A0) * v), h * (.62 * v + .38 * v * v) + lift * np.abs(2 * u - 1) ** 5 * (1 - v) ** 2 + o, B0 + (B1 - B0) * v], -1); m = max(7, int(A0 * 2 / .9)); sheet(f, m, 6, tile, ROOF); sheet(lambda u, v: f(1 - u, v * .3, -.12), m, 3, red, GRAIN) 
                e = f(np.linspace(0, 1, m), np.zeros(m)); sweep(e - [0, .05, 0], ring(.09, 6), dark, up=(0, 1, 0)); q = np.linspace(0, 1, 7); r = f(np.zeros(7), q); sweep(r + [0, .06, 0], ring(.13, 6), dark, up=(0, 1, 0)); turn([(0, 0), (.13, .08), (.10, .3), (0, .5)], GOLD, *(r[0] + [0, .05, 0]), 8)
                for i in range(max(2, int(A0 * 2 / 1.1))): t = (i + .5) / max(2, int(A0 * 2 / 1.1)); p = f(np.array([t]), np.array([0.]))[0]; bx(.12, .14, .7, '#7f2a1f', p[0], p[1] - .26, p[2] - .42, ch=0)
        bx(tw + .35, .22, td + .35, dark, 0, h, 0, cell=3); bx(tw - .1, .06, td - .1, '#5b8478', 0, h + .2, 0, cell=3)
        for s in (-1, 1): bx(.18, .30, td + .4, dark, s * (tw / 2 + .1), h + .08, 0); bx(tw + .4, .30, .18, dark, 0, h + .08, s * (td / 2 + .1))
def windTower(x, z, w, h, y=0):
    CREAM, BR, BD, TEAL = '#d8c092', '#ad7049', '#8f5638', '#159a9c'
    with at(x, y, z):
        b = h * .62; box(w * 1.06, .9, w * 1.06, '#c2a87c', 0, 0, 0, STONE, ch=.08); box(w, b, w, BR, 0, 0, 0, BRICK, ch=.05, top=(.90, .90)); v = w * .92; [bx(v * 1.05, .14, v * 1.05, CREAM, 0, q, 0) for q in (b, b + .74)]; box(v * .985, .62, v * .985, '#ffffff', 0, b + .13, 0, TILE, ch=.02); y0 = b + .88; hh = h - y0 - .7; box(v * .55, hh, v * .55, '#1d1611', 0, y0, 0); m = 3 if w < 2.9 else 4; g = (v - .4) / m
        for i in range(4):
            with at(ry=i * pi / 2):
                bx(.22, hh, .22, BR, -v / 2 + .11, y0, v / 2 - .11); [bx(.09, hh - .1, .5, CREAM, -v / 2 + .2 + j * g, y0, v / 2 - .3) for j in range(1, m)]; [archwall(g - .09, .5, (g - .09) / 2 - .015, .14, .24, .10, CREAM, -v / 2 + .2 + (j + .5) * g, y0 + hh - .5, v / 2 - .05, n=8) for j in range(m)]; [rod((q * v * .25, y0 + hh * .74, v / 2 - .3), (q * v * .25, y0 + hh * .74, v / 2 + .5), .05, '#5b3d24') for q in (-1, 1)]
                if i % 2 == 0 and b > 3: bx(.14, b * .3, .08, BLACK, 0, b * .4, w * .475)
                turn([(.14, 0), (.16, .05), (.08, .26), (0, .4)], TEAL, v * .5, h - .16, v * .5, 8, round_=True)
        bx(v * 1.02, .2, v * 1.02, BD, 0, h - .7, 0); bx(v * 1.12, .16, v * 1.12, CREAM, 0, h - .5, 0); bx(v * 1.2, .16, v * 1.2, BR, 0, h - .34, 0)
def portal(w, h, ow, oh, d, x, z, open_=.5):
    CREAM, TEAL = '#d8c092', '#159a9c'; a = ow / 2; rise = min(oh * .5, a * .95); sp = oh - rise; f = d / 2
    with at(x, .1, z):
        archwall(w, h, a + .1, sp, rise + .1, d, CREAM, 0, 0, f, GRAIN, n=20); tw = min(w - .7, ow + 1.5 + w * .08); th = min(h - .5, oh + 1.1); archwall(tw, th, a + .28, sp, rise + .28, .10, '#ffffff', 0, 0, f + .08, TILE, soffit=CREAM, n=20); A = arch(a + .15, sp, rise + .15, 26); sweep(np.c_[A, np.full(len(A), f + .1)], ring(.13, 8), TEAL, up=(0, 0, 1))
        for s in (-1, 1): bx(.18, th, .22, TEAL, s * tw / 2, 0, f + .04); turn([(.24, 0), (.24, .2), (.15, .32), (.14, h - .5), (.22, h - .3), (.22, h - .1), (0, h - .1)], '#d3b885', s * (w / 2 - .12), 0, f, 12)
        bx(tw + .18, .18, .24, TEAL, 0, th - .06, f + .04); bx(w + .3, .20, d + .3, CREAM, 0, h, 0); bx(w + .55, .14, d + .5, '#c2a87c', 0, h + .2, 0); [bx(.5, .4, .35, '#ad7049', (i - (int(w) - 1) / 2) * w / int(w), h + .34, f - .2, k=BRICK) for i in range(int(w))]
        i = lambda u, v: np.stack([(u - .5) * ow, v * oh, 0 * u - f + .03], -1); p = sheet(i, 9, 9, '#ffffff', GRAIN); v = np.repeat(np.linspace(0, 1, 9), 9); p[2][:] = lin('#8a7558')[None] * (.7 * np.exp(-v * 4) + .10)[:, None]
        L = ow * (1 - open_) / 2 + .2
        for s in (-1, 1):
            with at(s * (a - L / 2), 0, -f + .35): q = min(oh * .94, sp + rise * .55); box(L, q, .16, '#59635f', 0, 0, 0, RIB, ch=.03); [bx(L, .16, .28, '#454e4b', 0, e * q, 0) for e in (.02, .34, .66, .95)]; [bx(.16, q, .26, '#454e4b', e * (L / 2 - .08), 0, 0) for e in (-1, 1)]; [bx(.2, .28, .03, GOLD if e % 2 else BLACK, -s * (L / 2 - .34), .3 + e * .28, .10, ch=0) for e in range(5)]
        [bx(ow * .14, .06, .06, '#ffe2a0', e * ow * .25, oh * .8, -f + .1, k=0, ch=0) for e in (-1, 0, 1)]
OPS = dict(B=B, W=W, C=C, H=H, R=R, P=P, F=F, Q=Q, S=S, ball=ball_, pipe=pipes, dish=dish_, mound=mound, crates=crates_, drums=drums_, lamp=lamp_, ac=ac_, vent=vent_, mast=mast_, whip=whip_, barrier=barrier_, rail=rail_, container=container_, tyres=tyres_, truck=truck_, net=net, bags=lambda a, b, c, d, r, y: bags(a, b, c, d, max(2, int(r * 1.5)), max(y, .12)), stain=stain, disc=disc, lathe=lathe, tri=tri, tree=tree, drone=drone, hip=hip, windTower=windTower, portal=portal)
def play(nodes):
    for e in nodes:
        a = e['a']
        while a and a[-1] is None: a.pop()
        o = {'cut': e['cut']} if 'cut' in e else {}
        fn = OPS[e['o']]
        if None in a: d = fn.__defaults__ or (); names = fn.__code__.co_varnames[:fn.__code__.co_argcount]; first = len(names) - len(d); a = [d[i - first] if v is None else v for i, v in enumerate(a)]
        with mat(e.get('m', [1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0])): fn(*a, **o)
def flagpole(x, z, h, w=3.4):
    """the real flag, cloth in the wind"""
    code = dict(usa='us', china='cn', russia='ru', israel='il', ukraine='ua', iran='ir')[army]; fine = dict(usa=(60, 40), china=(48, 32), israel=(48, 34)).get(army, (13, 13)); fl = np.asarray(Image.open(f'flags/{code}.png').convert('RGB').resize((fine[0], fine[1]), Image.LANCZOS), np.float32)[::-1] / 255
    drum(.45, .5, '#a9a597', x, .25, z, 12); rod((x, .3, z), (x, h, z), .08, '#d8d8d0', 8); ball(.16, GOLD, x, h + .1, z, 10); nu, nv = fine
    for s in (1, -1):
        f = lambda u, v: np.stack([x + .08 + u * w, h - .25 - w * .66 * (1 - v) - .25 * u * u, z + .22 * np.sin(u * 7) * u + .012 * s], -1); p = sheet(f, nu, nv, '#ffffff', 0); p[1][:] *= s * np.sign(p[1][:, 2:3].mean() or 1); parts[-1] = (p[0], p[1], p[2], p[3], p[4] if s > 0 else p[4][:, ::-1]); p[2][:] = lin(fl.reshape(-1, 3))
POLE = dict(usa=(-10.2, 8.6), china=(10.2, 9.2), russia=(-6.4, 9.2), israel=(-9.6, 6.4), ukraine=(-10.4, 9.2))
types = only or [t for t in D if t != 'color' and not (army == 'iran' and t == 'hq')]; studio(); patterns(f'{out}/patterns.webp'); shots = []
for t in types:
    t0 = time.time(); parts.clear(); blocks.rnd = globals()['rnd'] = np.random.default_rng(len(t) * 7 + 3); play(D[t]['body'])
    if t == 'hq': flagpole(*POLE[army], 9.5)
    o = [finish(out, f'{army}-{t}', DUST, 24)]
    if D[t].get('turret'): parts.clear(); play(D[t]['turret']); g = finish(out, f'{army}-{t}-gun', None, 24); p = D[t]['pivot']; g.location = (p[0], -p[2], p[1]); o.append(g)
    S_ = {'turret': 9, 'aadefence': 9, 'airfield': 33, 'superweapon': 27, 'hq': 25, 'factory': 23, 'barracks': 17, 'radar': 18}.get(t, 20); big = t in ('hq', 'factory', 'superweapon')
    shot(f'{out}/{t}.png', (S_ * .85, S_ * 1.02, S_ * 1.5), (0, S_ * .13, 0), 40, 900, 675, 24); shots.append(f'{out}/{t}.png'); [bpy.data.objects.remove(q) for q in o]; print('STEP', army, t, round(time.time() - t0), flush=True)
for i in range(0, len(shots), 4):
    im = [Image.open(s).convert('RGB') for s in shots[i:i + 4]]; W_ = Image.new('RGB', (1800, 675 * ((len(im) + 1) // 2))); [W_.paste(q, (900 * (j % 2), 675 * (j // 2))) for j, q in enumerate(im)]; W_.save(f'{out}/sheet-{army}-{i // 4}.jpg', quality=88)
sys.stdout.flush(); os._exit(0)
