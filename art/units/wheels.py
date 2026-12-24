"""Trucks, carriers, launchers, guns on wheels and tracks, construction machines. Shares everything with vehicles.py."""
from vehicles import *
tilt = lambda e, x=0, y=0, z=0: at(x, y, z, 0, -e)

# ---------- wheels, cabs, chassis ----------
def wheel(r, w, x, y, z, s, hub=None):
    with at(x, y, z, 0, 0, -s * pi / 2):
        turn([(r * .62, -w / 2), (r * .9, -w / 2), (r, -w * .34), (r, w * .34), (r * .93, w / 2), (r * .64, w / 2), (r * .6, w * .42)], '#2a2a28', n=20, k=0); turn([(r * .62, w * .44), (r * .56, w * .3), (r * .34, w * .2), (r * .3, w * .4), (r * .18, w * .46), (0, w * .46)], hub or HUB, n=14, k=0)
        for i in range(14): a = i * 2 * pi / 14; bx(.05, w * .8, r * .2, '#3a3936', math.cos(a) * (r + .005), -w * .4, math.sin(a) * (r + .005), ry=-a, k=0, ch=0)
        for i in range(6): a = i * pi / 3; bx(.05, .04, .05, STEEL, math.cos(a) * r * .44, w * .27, math.sin(a) * r * .44, k=0, ch=0)
def guard(x, z, r, w, a0=.15, a1=pi - .15, col=None):
    a = np.linspace(a0, a1, 7); sweep([(x, r + .02 + (r + .12) * math.sin(q), z + (r + .12) * math.cos(q)) for q in a], rect(w, .045), col or DARK, GRAIN, up=(0, 0, 1) if False else (0, .02, 1), smoothed=False)
CABS = dict(
 bonnet=dict(cab=[(1.2, 0), (1.25, 1.2), (1.65, 2.05), (2.9, 2.05), (2.9, 0)], hood=[(0, 0), (0, .85), (.2, 1.05), (1.3, 1.2), (1.3, 0)], g=((1.25, 1.2), (1.65, 2.05)), door=2.2), old=dict(cab=[(1.05, 0), (1.1, 1.2), (1.35, 2.1), (2.6, 2.1), (2.6, 0)], hood=[(0, 0), (0, .8), (.35, 1.1), (1.15, 1.2), (1.15, 0)], g=((1.1, 1.2), (1.35, 2.1)), door=1.85),
 flat=dict(cab=[(.1, 0), (0, .95), (.55, 2.15), (2.2, 2.15), (2.2, 0)], g=((0, .95), (.55, 2.15)), door=1.35), tall=dict(cab=[(0, 0), (0, 1.15), (.18, 2.3), (2, 2.3), (2, 0)], g=((0, 1.15), (.18, 2.3)), door=1.05),
 nose=dict(cab=[(.9, 0), (.95, .95), (1.35, 1.85), (2.7, 1.85), (2.7, 0)], hood=[(0, .1), (0, .7), (1, .97), (1, 0)], g=((.95, .95), (1.35, 1.85)), door=1.95), slant=dict(cab=[(.35, 0), (0, .5), (1.35, 1.95), (2.7, 1.95), (2.7, 0)], g=((.45, .98), (1.35, 1.95)), door=1.85))
class T: pass
def truck(L=7.6, W=2.7, axles=(2.5, -1.3, -2.7), r=.62, kind=None, y=1.05, deck=True, load=0):
    c = CABS[kind or A['cab']]; t = T(); f = t.front = L / 2; Y = y - .25; P = lambda q: [(f - d, Y + h) for d, h in q]; n = max(d for d, _ in c['cab']); t.roof = Y + max(h for _, h in c['cab']); t.bed = y + .1; t.back = f - n - .15; t.L = t.back + f - .1
    for s in two: bx(.14, .28, L - .5, '#2b2c2b', s * .48, y - .27, -.1)
    for z in np.arange(-f + .4, f - .5, 1.1): bx(.95, .14, .1, '#2b2c2b', 0, y - .2, z)
    loft(P(c['cab']), W, bev=.05); hood = c.get('hood')
    if hood: loft(P(hood), W * .9, bev=.05); [grille(.1, .5, s * W * .4, Y + .9, f - .75, 4) for s in ()]; bx(.03, .02, .9, DARK, 0, Y + 1.14, f - .75, rx=.13, ch=0)
    (d0, h0), (d1, h1) = c['g']; dy, dz = h1 - h0, d0 - d1; l = math.hypot(dy, dz)
    with at(0, Y + h0, f - d0, 0, math.atan2(dz, dy)):
        for s in two: bx(W * .42, l * .72, .03, GLASS, s * W * .225, l * .15, .005, ch=.01); bx(W * .4, .02, .012, '#5f8aa0', s * W * .225, l * .7, .022, ch=0); rod((s * W * .1, l * .12, .04), (s * W * .3, l * .5, .04), .014, '#151617', 4)
        bx(W * .92, .09, .12, DARK, 0, l * .9, .05)
    fr = f - c['cab'][0][0] * (0 if hood else 1); z = f + .02
    bx(W, .3, .28, DARK, 0, y - .46, f + .02, ch=.05); [(lampbox(s * (W / 2 - .3), y - .3, f + .2), bx(.09, .12, .16, '#c8742a', s * (W / 2 - .08), y - .05, f - .06, ch=.01), pipe([(s * .55, y - .4, f + .15), (s * .55, y - .55, f + .28), (s * .35, y - .55, f + .28), (s * .35, y - .4, f + .15)], .025, STEEL, 5, .05)) for s in two]
    q = (min(h for d, h in (hood or c['cab']) if d < .05 and h > .3)); [bx(W * .5, .045, .05, '#1b1c1c', 0, Y + .12 + i * (q - .2) / 5, f - .0 - (.09 if kind == 'x' else 0), ch=0) for i in range(5)]
    for s in two:
        zd = f - c['door'] - .1; gy = Y + h1 - .78; bx(.03, .52, .78, GLASS, s * (W / 2 + .002), gy, zd, ch=.01); [bx(.035, 1.55 if h1 > 1.9 else 1.35, .025, DARK, s * (W / 2), Y + .15, zd + e, ch=0) for e in (-.52, .5)]; bx(.05, .04, .18, STEEL, s * (W / 2 + .02), gy - .2, zd - .3, ch=.01)
        rod((s * W / 2, gy + .45, zd + .5), (s * (W / 2 + .3), gy + .5, zd + .62), .02, GUN, 4); bx(.05, .38, .2, GUN, s * (W / 2 + .32), gy + .1, zd + .62, ch=.015); [bx(.24, .05, .5, STEEL, s * (W / 2 - .05), y - .75 + i * .32, zd, ch=.01) for i in (0, 1)]
        for i, z in enumerate(axles): wheel(r, .46, s * (W / 2 - .2), r, z, s); (guard(s * (W / 2 - .2), z, r, .5) if i == 0 or not deck else None)
        cyl(.27, 1.15, HUB, s * (W / 2 - .42), y - .28, (axles[0] + axles[-2 if len(axles) > 2 else -1]) / 2 - .4, n=14, c=.05)
        bx(.28, .1, .06, RED, s * (W / 2 - .3), y - .1, -f + .08, ch=.01); bx(.5, .35, .03, RUB, s * (W / 2 - .25), y - .75, -f + .05, ch=0)
    [cyl(.13, .02, STEEL, 0, r, z, 'x', 6) for z in axles]; [rod((-W / 2 + .3, r, z), (W / 2 - .3, r, z), .07, '#2b2c2b', 6) for z in axles]
    bx(W * .5, .1, .7, DARK, 0, t.roof, f - n + .75); [ball(.05, '#e08a2a', q * .3, t.roof + .02, f - n + 1.25, 6) for q in (-1, 0, 1)]
    rod((W / 2 - .15, y, t.back + .02), (W / 2 - .15, t.roof + .35, t.back + .02), .06, '#3b3836', 7); aerial(-W / 2 + .25, t.roof - .02, f - n + .3, 1.5)
    if deck:
        z = (t.back - f + .1) / 2; bx(W, .1, t.L, DARK, 0, t.bed - .04, z); [bx(W * .98, .015, .06, '#23241f', 0, t.bed + .055, z - t.L / 2 + .3 + i * .45, ch=0) for i in range(int(t.L / .45))]
        for s in two: bx(.06, .16, t.L, HUB, s * W / 2, t.bed - .08, z); [bx(.05, .07, .1, STEEL, s * (W / 2 + .03), t.bed - .02, z - t.L / 2 + .4 + i * .8, ch=0) for i in range(int(t.L / .8))]; bx(.4, .42, .9, None, s * (W / 2 - .22), y - .5, axles[-1] - 1.0 if axles[-1] - 1.4 > -f else (axles[-1] + axles[0]) / 2 + .8)
    return t
def mount(t, z, r=.8): turn([(r, 0), (r, .08), (r * .88, .12), (r * .85, .36), (0, .36)], DARK, 0, t.bed, z, 22, k=GRAIN); bolts([(math.cos(a) * r * .94, t.bed + .1, z + math.sin(a) * r * .94) for a in np.arange(10) * pi / 5], 'y')
def jack(x, y, z, s): rod((x, y, z), (x + s * .3, y - .05, z), .09, HUB, 6); cyl(.08, y - .1, STEEL, x + s * .32, .08, z, 'y', 8); cyl(.26, .07, DARK, x + s * .32, .02, z, 'y', 12)

# ---------- weapons ----------
def pod(w, h, l, nx, ny, r=None, col=None, lids=None, ribs=3, back=True):
    """launch box firing along +z, its tubes open or closed by lids"""
    r = r or min(w / nx, h / ny) * .4; bx(w, h, l, col, 0, -h / 2, l / 2, ch=.03); [bx(w + .07, h + .07, .09, HUB, 0, -h / 2 - .035, l * (i + .5) / ribs, ch=.015) for i in range(ribs)]; bx(w + .08, h + .08, .12, DARK, 0, -h / 2 - .04, l - .07, ch=.02); n = 10 if nx * ny > 12 else 14
    for i in range(nx * ny):
        x, y = ((i % nx + .5) / nx - .5) * w, ((i // nx + .5) / ny - .5) * h
        if lids: turn([(r, 0), (r, .03), (r * .6, .06), (0, .06)], lids, x, y, l, n, rx=pi / 2, k=0)
        else: turn([(r * 1.12, 0), (r * 1.12, .05), (r * .92, .05), (r * .9, .012), (0, .012)], STEEL, x, y, l, n, rx=pi / 2, k=0); turn([(r * .88, 0), (0, .001)], '#0d0e0f', x, y, l + .016, n, rx=pi / 2, k=0)
        if back and nx * ny <= 12: turn([(r * .9, 0), (r * .8, .03), (0, .03)], STEEL, x, y, -.03, n, rx=pi / 2, k=0)
def missile(l, r, x, y, z, col='#d8d3c2', tip=None, fins=True, n=14):
    turn([(0, 0), (r * .7, 0), (r * .8, .05), (r, .1), (r, l * .74), (r * .86, l * .84), (r * .5, l * .94), (0, l)], col, x, y, z, n, rx=pi / 2, k=0); turn([(r * 1.015, 0), (r * 1.015, .12)], tip or C, x, y, z + l * .66, n, rx=pi / 2, k=0); turn([(r * 1.012, 0), (r * 1.012, .05)], DARK, x, y, z + l * .35, n, rx=pi / 2, k=0)
    if fins:
        for i in range(4):
            with at(x, y, z, 0, 0, pi / 4 + i * pi / 2): solid([(a, r * .9, b) for a in (-.02, .02) for b in (.12, .7)] + [(a, r * 2.6, b) for a in (-.01, .01) for b in (.1, .4)], '#b9b4a4', 0, 0); solid([(a, r * .9, l * .55 + b) for a in (-.015, .015) for b in (0, .35)] + [(a, r * 1.8, l * .55 + b) for a in (-.01, .01) for b in (0, .12)], '#b9b4a4', 0, 0)
def radar(r, y, z, col=None, tilt_=0):
    """dish facing +z on its yoke"""
    with at(0, y, z, 0, -tilt_): q = np.linspace(0, 1, 6); turn(np.concatenate([np.stack([r * q, .34 * r * q * q], 1), [[r * 1.03, .38 * r]], np.stack([r * q, .34 * r * q * q + .06 * r], 1)[::-1]]), col or '#c9c7b8', 0, 0, 0, 22, rx=pi / 2, k=0); [rod((r * .8 * math.cos(a), r * .8 * math.sin(a), .22 * r), (0, 0, .9 * r), .02, STEEL, 4) for a in (.5, 2.6, 4.7)]; cyl(.1 * r, .22 * r, GUN, 0, 0, .8 * r, n=8); bx(.4, .4, .3, DARK, 0, -.2, -.24)
def panel(w, h, y, z, rx=0, col='#c9c8ba', ry=0, x=0):
    """flat radar face"""
    with at(x, y, z, ry, rx): bx(w + .16, h + .16, .16, DARK, 0, -h / 2 - .08, -.06, ch=.03); m, n = max(2, round(w / .3)), max(2, round(h / .3)); [bx(w / m - .03, h / n - .03, .03, col, (i - (m - 1) / 2) * w / m, (j - n / 2) * h / n + .015, .035, ch=0) for i in range(m) for j in range(n)]
def twin(x, l, r=.055, y=0, z=0, gap=.17, vertical=True):
    for q in two: a, b = (x, y + q * gap) if vertical else (x + q * gap, y); cyl(r, l, GUN, a, b, z, n=9, r2=r * .8); cyl(r * 1.7, .22, GUN, a, b, z + l - .22, n=9); cyl(r * 1.5, l * .3, STEEL, a, b, z, n=9); [cyl(r * 1.75, .03, GUN, a, b, z + .1 + i * l * .06, n=9, c=.004) for i in range(4)]
def seat(x, y, z): bx(.42, .08, .42, '#33342f', x, y, z, ch=.03); bx(.42, .5, .08, '#33342f', x, y + .06, z - .2, rx=-.15, ch=.03)
def ramps(y, z0, z1, x, h): [solid([(s * (x + a), yy, z) for a in (-.05, .05) for yy, z in ((y, z0), (y, z1), (y + h, z0 + .1), (y + h * .85, (z0 + z1) / 2))], bev=.015) for s in two]

SPG = dict(f=1.9, top=1.7, nose=1.1, R=3.6, N=3.6, wheels=7, skirt=6)
def artillery():
    if army == 'iran':
        t = truck(L=8); mount(t, -2); bx(2.4, .5, .5, None, 0, t.bed + .06, t.back - .4); [jack(s * 1.15, 1, -3.6, s) for s in two]; yield (0, t.bed + .3, -2)
        bx(1.5, .4, 1.6, DARK, 0, .06, 0, ch=.05); ramps(.2, -1, .6, .95, 1.1); [rod((s * .6, .4, .7), (s * .6, 1.4, .3), .07, STEEL, 8) for s in two]
        with tilt(.5, 0, 1.1, -1.5): pod(2.3, 1.25, 3.7, 7, 4, col=None); [bx(2.42, 1.37, .16, C, 0, -.685, 1.7, ch=.02)]
        seat(-1.2, .3, .2)
    elif army == 'usa':
        hull(**dict(SPG, W=3.8)); yield (0, 1.62, -.9); ringbase(1.35); plan([(1.2, 1.95), (1.72, 1.3), (1.72, -2.1)], 0, 1.5, s=.9, dz=-.08, bev=.05); bx(2.4, .8, .45, None, 0, .28, -2.3); bx(1.2, .9, .05, HUB, 0, .3, -2.55)
        with tilt(.3, 0, .85, 1.5): bx(.95, .75, .8, DARK, 0, -.37, .1, ch=.07); gun(5.4, 0, .2, .16, sleeve=.3, brake=True)
        hatch(.7, 1.5, -.2, .38, 6); hatch(-.6, 1.5, -1, .3, 0); mg(.7, 2.05, 0, shield=True); sight(-.75, 1.5, .5); aerial(1.2, 1.45, -1.6); aerial(-1.3, 1.45, -1.6, 1.4)
        for s in two: flash(1.3, .3, s * 1.66, .8, -.8, s, rx=-.1); smoke(s * 1.5, 1.0, 1.1, s); bx(.12, .5, .7, HUB, s * 1.72, .3, .5); pack(s * 1.75, .3, -1.7, .22, .4, .6)
    elif army == 'china':
        t = truck(L=9.4, W=2.9, axles=(3.5, 2, -1.7, -3.2)); mount(t, -2.1, 1); bx(2.7, .72, .7, None, 0, t.bed + .06, t.back - .5); [jack(s * 1.25, 1, z, s) for s in two for z in (-4.3, .55)]; yield (0, t.bed + .3, -2.1)
        bx(1.9, .45, 2, DARK, 0, .05, -.4, ch=.05); [(rod((s * .5, .3, .8), (s * .5, 1.0, .75), .11, HUB, 8), rod((s * .5, 1.0, .75), (s * .5, 1.6, .7), .07, '#c9ccc4', 8)) for s in two]; ramps(.2, -2.2, -.7, 1.0, 1.0)
        with tilt(.42, 0, 1.05, -2.1):
            for s in two:
                with at(s * .73): pod(1.32, 1.3, 4.6, 2, 2, r=.27, ribs=5); flash(1.6, .34, s * .69, .1, 2.35, s)
    elif army == 'russia':
        hull(**dict(SPG, f=2, top=1.6, skirt=6)); [cyl(.27, 1.1, HUB, s * .8 - .55, 1.42, -3.8, 'x', 14, c=.05) for s in two]; yield (0, 1.55, -.8)
        drum(1.35, .14, DARK, 0, -.1, 0, 24); bx(2, .45, 2.2, DARK, 0, 0, 0, ch=.05); ramps(.1, -1.4, 1.0, 1.42, 1.15)
        with tilt(.32, 0, 1, -1.5): pod(2.5, 1.35, 3.4, 6, 3, r=.165, ribs=3); bx(2.2, .12, 3.0, HUB, 0, .68, 1.6); [flash(1.3, .3, s * 1.29, .15, 1.7, s) for s in two]
        sight(-1.0, 1.0, .75, .34, .3, .3); aerial(1.3, 1, -1.3)
    elif army == 'israel':
        hull(**dict(SPG, W=3.6, f=.2, top=1.85, N=3.7, deck=False)); bx(1.1, .8, .07, HUB, 0, .72, -3.62); yield (0, 1.75, -1)
        drum(1.0, .12, DARK, 0, -.06, 0, 22); plan([(.35, 1.7), (.8, .5), (.8, -1.6)], 0, 1.1, s=.72, dz=-.18); hatch(0, 1.08, -.8, .32); sight(0, 1.08, 0, .46, .42, .45); aerial(.4, 1.05, -1.4)
        with tilt(.28, 0, .75, -1.3):
            cyl(.14, 2.2, STEEL, -1.1, 0, 1.2, 'x', 10)
            for s in two:
                with at(s * 1.38): pod(1, 1.15, 3.6, 2, 2, r=.2, ribs=4); flash(1, .32, s * .53, .1, 1.5, s)
    else:
        t = truck(L=8.8, axles=(3.1, 1.6, -2, -3.4)); mount(t, -2.2); bx(2.5, .72, .8, '#7d6a42', 0, t.bed + .06, t.back - .5, k=WOOD); [bx(.1, .74, .84, STEEL, q, t.bed + .06, t.back - .5) for q in (-.9, .9)]
        for s in two: rod((s * 1.0, 1.0, -4.1), (s * 1.75, .14, -4.75), .1, HUB, 6); bx(.62, .1, .62, STEEL, s * 1.75, .02, -4.78, ch=.02); solid([(s * 1.75 + a, y, -5.0 + b) for a in (-.25, .25) for y, b in ((0, 0), (.4, -.03), (.02, -.08))], STEEL, bev=0)
        yield (0, t.bed + .3, -2.2); bx(1.3, .55, 1.8, DARK, 0, .02, -.3, ch=.06); [solid([(s * (.62 + a), y, z) for a in (-.08, .08) for y, z in ((.3, -.9), (.3, .6), (1.45, .3), (1.45, -.4))], bev=.02) for s in two]
        for s in two: solid([(s * a, y, z - q) for a, y, z in ((.35, .4, .75), (1.35, .4, .45), (1.35, 1.65, .3), (.35, 1.9, .6)) for q in (0, .05)], bev=.012); flash(.55, .24, s * .9, 1.15, .57, ry=s * .29, rx=-.12)
        with tilt(.45, 0, 1.15, .2): bx(.55, .55, 1.8, DARK, 0, -.27, -.85, ch=.05); cyl(.14, 2.9, HUB, 0, .38, -1.3, n=12); cyl(.1, 1.5, STEEL, 0, -.36, -.6, n=10); gun(5.4, 0, 0, .15, sleeve=.25, brake=True, evac=False); bx(.34, .3, .5, STEEL, 0, -.15, -1.95)
        seat(-.95, .3, -.5); [cyl(.09, .7, '#8c8a52', .8 + (i % 2) * .22, .08, -1.0 - (i // 2) * .22, 'y', 8, c=.05) for i in range(4)]

def carrier(L=7.2, W=2.9, nose=1.6):
    h = L / 2; loft([(-h, .75), (-h - .05, 1.42), (-h + .3, 1.55), (h - nose * .2, 1.42), (h, 1.22), (h - .5, .7)], W, bev=.05); loft([(-h - .03, 1.5, W * .97), (-h + .3, 2.05, W * .76), (h - nose - .4, 2.05, W * .76), (h - .12, 1.3, W * .9), (h - .2, 1.2, W * .9), (-h, 1.4, W * .97)], W, bev=.05)
    a = math.atan2(.75, nose + .3); y = lambda z: 2.05 - (h - nose - .4 - z) * -.75 / (nose + .28)
    for s in two:
        for z in (2.35, .85, -.75, -2.3): wheel(.6, .46, s * (W / 2 - .1), .6, z, s); guard(s * (W / 2 - .06), z, .6, .3, .5, pi - .5)
        lampbox(s * 1.0, 1.42, h - .02); bx(.12, .1, .05, RED, s * 1.15, 1.2, -h - .04); hatch(s * .5, 2.04 - .02, h - nose - .72, .26, 3); smoke(s * 1.1, 1.75, 1.1, s, 4); bx(.35, .3, 1.0, HUB, s * 1.22, 1.55, -1.7); flash(1.1, .28, s * 1.3, 1.72, -.3, s, rx=-.62); [cyl(.1, .5, STEEL, s * 1.32, 1.45, -3.2, n=8)]
        bolts([(s * (W / 2 + .003), 1.3, z) for z in np.linspace(-3.2, 3, 9)]); cable([(s * .9, 1.55, h - .45), (s * .5, 1.7, h - .8), (s * .2, 1.6, h - .55)])
    with at(0, 2.05 - .75 * .45, h - nose - .4 + (nose + .28) * .45, 0, a): bx(W * .62, .05, .9, None, 0, 0, 0); bx(W * .7, .1, .06, DARK, 0, .03, .55)
    grille(.95, .8, -.45, 2.03, -2.75, 6); hatch(.6, 2.03, -2.5, .33, 0); bx(1.4, .9, .06, HUB, 0, .8, -h - .05); roll(-.2, 2.2, -1.9, .9); aerial(1.0, 1.9, -3.2); aerial(-1.0, 1.9, -3.2, 1.3)
def antiair():
    if army == 'iran':
        t = truck(L=8); mount(t, -2); bx(1.6, 1.0, .85, None, 0, t.bed + .06, t.back - .5); bx(.6, .7, .03, DARK, .3, t.bed + .2, t.back - .95); cyl(.12, .7, GUN, 0, t.bed + 1, t.back - .5, 'y', 8); radar(.75, t.bed + 1.75, t.back - .45); yield (0, t.bed + .3, -2)
        bx(1.4, .5, 1.6, DARK, 0, .05, 0, ch=.05); ramps(.3, -1, .7, .72, .95); [rod((s * .4, .4, .7), (s * .4, 1.3, .25), .06, '#c9ccc4', 8) for s in two]
        with tilt(.55, 0, 1.05, -1.3): bx(2.1, .14, .3, STEEL, 0, -.22, .8); bx(2.1, .14, .3, STEEL, 0, -.22, 2.2); [(bx(.16, .2, 3.4, DARK, x, -.15, 1.7), missile(4.2, .2, x, .28, 0)) for x in (-.85, 0, .85)]
    elif army == 'usa':
        carrier(); yield (0, 2, -.4); drum(.95, .08, DARK, 0, -.04, 0, 22); plan([(.5, 1.1), (.85, .5), (.85, -1.1)], 0, .8, s=.78); drum(.44, .5, '#c9cdcd', 0, .8, -.6, 18, c=.05); [bx(.02, .3, .3, '#8f9696', math.cos(a) * .44, .9, -.6 + math.sin(a) * .44, ry=-a, ch=0) for a in np.arange(8) * pi / 4]
        with tilt(.3, 0, .85, -.5):
            cyl(.12, 1.9, STEEL, -.95, 0, .4, 'x', 10); cyl(.075, 2.0, GUN, 0, -.35, .6, n=10); cyl(.11, .4, GUN, 0, -.35, 2.4, n=10); bx(.4, .4, .8, DARK, 0, -.55, .6)
            for s in two:
                with at(s * 1.2): pod(.75, .8, 1.9, 2, 2, r=.155, col=None, ribs=2)
        sight(.3, .8, .5, .4, .34, .35); aerial(-.6, .8, -.95)
    elif army == 'china':
        hull(**dict(SPG, W=3.5, skirt=5)); yield (0, 1.62, -.4); drum(1.2, .14, DARK, 0, -.1, 0, 24); plan([(.7, 1.2), (1.05, .5), (1.05, -1.5)], 0, 1.15, s=.87, bev=.05); cyl(.16, .7, GUN, 0, 1.15, -.9, 'y', 10); radar(.85, 1.95, -.7); hatch(-.45, 1.13, .1, .28, 4); sight(.45, 1.13, .3, .38, .32, .4); bx(.9, .05, .4, C, 0, 1.13, .75)
        with tilt(.35, 0, .75, .2):
            for s in two: bx(.55, .75, 1.7, None, s * 1.4, -.37, -.2, ch=.05); twin(s * 1.4, 3.2, z=.6); bx(.4, .4, .5, HUB, s * 1.4, .38, -.5); [bx(.02, .04, .9, DARK, s * 1.69, -.2 + i * .13, -.2, ch=0) for i in range(4)]
    elif army == 'russia':
        hull(**dict(SPG, W=3.6, top=1.6)); yield (0, 1.52, -.4); drum(1.25, .14, DARK, 0, -.1, 0, 24); loft([(1.2, 0), (.9, 1.1), (.2, 1.8), (-1.3, 1.8), (-1.5, 0)], 1.5, bev=.05); panel(1.05, .8, .62, 1.08, -.27, '#9aa08e'); cyl(.16, .5, GUN, 0, 1.8, -.8, 'y', 10); panel(1.5, .95, 2.5, -.75, -.2, '#aab09c'); hatch(.35, 1.79, -.1, .25, 3); sight(-.4, 1.8, 0, .3, .3, .3)
        with tilt(.42, 0, 1, -.4):
            for s in two:
                with at(s * 1.35, .25): pod(.8, .85, 2.5, 2, 2, r=.165, ribs=3); flash(1, .28, s * .44, .1, 1.1, s)
                twin(s * 1.3, 3.0, .05, -.5, 0, .11); bx(.42, .4, .9, DARK, s * 1.25, -.7, -.1)
    elif army == 'israel':
        carrier(nose=2.3); yield (0, 2, -.7); drum(1.1, .08, DARK, 0, -.04, 0, 24); plan([(.9, 1.1), (1.1, .3), (1.1, -1.4)], 0, .45, s=.92); panel(1.3, .85, 1.0, .98, -.3); [rod((s * .5, .3, .5), (s * .5, 1.0, .8), .05, STEEL, 6) for s in two]; ramps(.3, -1.5, -.4, 1.03, .7)
        with tilt(.75, 0, .55, -.9): pod(1.9, 1.05, 2.6, 4, 2, r=.18, lids='#c4c0a4'); [flash(.9, .3, s * .98, .1, 1.3, s) for s in two]
    else:
        t = truck(L=6, W=2.4, axles=(1.9, -1.7), r=.6, y=.95, kind='old'); mount(t, -1.5, .5); z = (t.back - t.front + .1) / 2
        for s in two: [bx(.05, .14, t.L, None, s * 1.17, t.bed + .06 + i * .17, z) for i in range(3)]; [bx(.07, .55, .07, STEEL, s * 1.2, t.bed, q, ch=.01) for q in (-2.8, -1.5, -.25)]
        bx(2.35, .5, .06, C, 0, t.bed + .06, -2.93); bx(.7, .42, .55, '#7d6a42', .7, t.bed + .06, -.4, k=WOOD); pack(-.7, t.bed + .06, -.45, .7, .35, .5); yield (0, t.bed + .4, -1.5)
        turn([(.3, 0), (.22, .1), (.18, 1.0), (.24, 1.1), (0, 1.1)], STEEL, n=12, k=GRAIN)
        for s in two: solid([(s * a, y, q - e) for a, y, q in ((.2, .5, .6), (1, .5, .35), (1, 1.68, .2), (.2, 1.9, .5)) for e in (0, .04)], bev=.01)
        with tilt(.5, 0, 1.15, .3): bx(1, .32, 1, DARK, 0, -.16, -.4, ch=.05); twin(.0, 2.7, .055, 0, 0, .22, False); [(bx(.32, .5, .5, '#59603f', s * .62, -.38, -.3, ch=.04), bx(.05, .12, .3, GUN, s * .25, -.05, -1.0)) for s in two]
        with at(-1, 1.7, .1, 0, -.35): turn([(.14, 0), (.36, .3), (.37, .36), (.33, .36), (0, .3)], '#e8e4c8', n=16, rx=pi / 2, k=0); rod((0, 0, 0), (.5, -.5, 0), .035, STEEL, 5)
        seat(.0, .55, -1.15)

def harvester():
    if army not in ('china', 'russia'): return
    big = army == 'china'; t = truck(L=9 if big else 8.2, W=2.9 if big else 2.7, axles=(3.3, 1.8, -1.6, -3.1) if big else (2.7, -1.4, -2.9)); l = t.back + t.front - .2; z = t.back - .1 - l / 2; b = t.bed
    if big:
        solid([(s * w / 2, y, z + q * d / 2) for s in two for q in two for w, d, y in ((2.3, l - .8, b + .1), (3.05, l + .05, b + 1.5))], bev=.03)
        for i in range(7):
            for s in two: q = z + (i - 3) * l / 7.2; solid([(s * (x + e), y, q + g) for x, y in ((1.12, b + .1), (1.5, b + 1.5)) for e in (0, .09) for g in (-.05, .05)], DARK, bev=.01)
        [bx(3.2, .14, .14, C, 0, b + 1.44, z + q * l / 2) for q in two]; [bx(.14, .14, l, DARK, s * 1.55, b + 1.44, z) for s in two]
        n = 13; r = lambda u, v: np.stack([(u - .5) * 2.9, b + 1.38 + .75 * np.clip(np.sin(u * pi), 0, 1) ** .7 * np.clip(np.sin(v * pi), 0, 1) ** .5 * (1 + .18 * np.sin(u * 17 + v * 9)), z + l * (.49 - v * .98)], -1); sheet(r, n, 17, '#a8843f', ROCK, .15)
    else:
        with at(0, b + 1.12, z - l / 2 + .05): turn([(0, 0), (.7, .04), (1.1, .16), (1.25, .35), (1.25, l - .45), (1.1, l - .26), (.7, l - .14), (0, l - .1)], '#ffffff', n=28, rx=pi / 2, k=CAMO); [turn([(1.27, 0), (1.29, .02), (1.29, .1), (1.27, .12)], q, 0, 0, l * e, 28, rx=pi / 2, k=0) for e, q in ((.12, STEEL), (.32, STEEL), (.47, C), (.52, C), (.7, STEEL), (.88, STEEL))]
        bx(.6, .04, l - .6, STEEL, 0, b + 2.36, z); [rod((s * .4, b + 2.35, z - l / 2 + .4), (s * .4, b + 2.35, z + l / 2 - .4), .02, STEEL, 4) for s in two]; [rod((s * .4, b + 2.7, z - l / 2 + .5), (s * .4, b + 2.7, z + l / 2 - .5), .022, '#c9a227', 5) for s in two]; [rod((s * .4, b + 2.3, q), (s * .4, b + 2.7, q), .02, '#c9a227', 5) for s in two for q in np.linspace(z - l / 2 + .5, z + l / 2 - .5, 5)]
        for q in (-1.1, 1.1): turn([(.42, 0), (.42, .16), (.36, .2), (0, .2)], DARK, 0, b + 2.36, z + q, 16, k=GRAIN); bx(.1, .06, .5, STEEL, 0, b + 2.56, z + q)
        for s in two: ladder(s * .75 if s > 0 else -.75, b + .1, b + 2.2, z - l / 2 - .03) if s > 0 else None; bx(.3, .4, l - .3, DARK, s * 1.12, b + .02, z); cyl(.09, l - 1, HUB, s * 1.28, b + .2, z - l / 2 + .5, n=8)
        bx(.6, .45, .3, HUB, -.5, b + .1, z - l / 2 - .05); [cyl(.09, .14, RED, -.65 + i * .3, b + .3, z - l / 2 - .32, n=8) for i in (0, 1)]
    return; yield

def special():
    if army == 'iran':
        t = truck(L=11, W=3, axles=(4.3, 2.8, -1.4, -2.9, -4.4), r=.68, kind='flat'); b = t.bed; bx(2.8, .8, 1, None, 0, b + .06, t.back - .6); [bx(.8, .55, .03, DARK, q * .7, b + .18, t.back - 1.11) for q in two]
        for s in two: bx(.3, .6, 5, None, s * 1.3, b + .06, -2.4); [bolts([(s * 1.46, b + .5, -4.6 + i * .55) for i in range(9)])]; rod((s * .5, b, -.6), (s * .5, b + .9, -.78), .12, HUB, 8); rod((s * .5, b + .9, -.78), (s * .5, b + 1.55, -.9), .07, '#c9ccc4', 8); jack(s * 1.25, .95, -5.2, s)
        with tilt(.2, 0, b + .65, -5):
            for s in two: bx(.16, .26, 8, DARK, s * .42, -.13, 4)
            [bx(1.0, .14, .14, DARK, 0, -.1, .4 + i * .8) for i in range(10)]; [turn([(.78, 0), (.78, .2), (.66, .2), (.66, 0), (.78, 0)], STEEL, 0, .95, q, 18, rx=pi / 2, k=GRAIN) for q in (1, 3.6, 6.2)]; [bx(.5, .4, .24, DARK, s * .4, .0, q + .1) for s in two for q in (1, 3.6, 6.2)]
            turn([(0, -.25), (.42, -.25), (.34, 0), (.5, .02), (.625, .3), (.625, 6.6), (.52, 7.6), (.34, 8.6), (.1, 9.6), (0, 9.8)], '#cfc6a8', 0, .95, 0, 26, rx=pi / 2, k=0); [turn([(.632, 0), (.632, w)], q, 0, .95, e, 26, rx=pi / 2, k=0) for e, w, q in ((6.1, .4, C), (2.2, .2, DARK), (4.4, .06, DARK), (6.62, .05, DARK), (.35, .1, DARK))]
            for i in range(4):
                with at(0, .95, 0, 0, 0, pi / 4 + i * pi / 2): solid([(a, r, q) for a in (-.035, .035) for r, q in ((.55, .1), (.55, 1.4), (1.2, .05), (1.2, .55))], DARK, bev=.01)
            rod((.5, 1.45, .8), (.5, 1.45, 6.2), .035, '#9a937c', 5)
    elif army == 'china':
        W = 4.6; loft([(-4.1, 1.25), (-4.2, 1.9), (1.6, 2.12), (4.3, 1.45), (4.1, 1.1)], W, bev=.06); bx(2.6, .8, 7.4, DARK, 0, .55, 0)
        for z in two:
            tracks(1.95, .95, 3.75, 1.34, 3, z * 2.05, .4); [solid([(s * (2.42 + a), y, z * 2.05 + q) for a in (0, .09) for y, q in ((1.05, -1.6), (1.05, 1.6), (1.75, 1.75), (1.75, -1.75))], bev=.02) for s in two]; [bolts([(s * 2.52, 1.65, z * 2.05 + q) for q in np.linspace(-1.5, 1.5, 6)]) for s in two]
        a = math.atan2(.67, 2.7)
        for i in range(2):
            for j in range(6): bx(.66, .14, .85, None if (i + j) % 3 else HUB, (j - 2.5) * .71, 1.87 - i * .245, 2.45 + i * .98, rx=a, ch=.025)
        for s in two: lampbox(s * 1.9, 1.62, 4.15); grille(1.2, 1.3, s * .85, 1.9, -3.1, 8); flash(1.3, .3, s * 2.52, 1.42, 2.05, s); bx(.7, .3, 1.5, None, s * 1.75, 2.0, -1.2 - 1.2); cyl(.13, .3, '#2a2523', s * 1.7, 1.6, -4.4, n=10); bx(.2, .1, .05, RED, s * 2.05, 1.5, -4.2)
        hatch(1.3, 2.05, 1.5, .3, 3); cable([(-1.9, 2.1, 1.4), (-1.9, 2.05, -.5), (-1.6, 2.05, -1.3)]); yield (0, 2.05, -.4)
        drum(1.75, .16, DARK, 0, -.13, 0, 28); plan([(.75, 2.5), (2, .9), (2, -1.5), (1.4, -2.1)], 0, 1, s=.82, dz=-.13, bev=.06); bx(2.0, .72, .8, DARK, 0, .14, 1.6, ch=.08); [gun(5, .5, 1.6, .15, sleeve=.35, x=s * .55, brake=True) for s in two]; era_wall([(.85, 2.48), (2.0, 1.0)], .34, .08, 4, .16)
        for s in two: pod_ = at(s * 2.02, .55, -1.55); pod_.__enter__(); pod(.5, .62, 1.9, 1, 2, r=.2, ribs=2); pod_.__exit__(None, None, None); smoke(s * 1.6, .95, .5, s, 5)
        hatch(.8, .98, -.6, .4, 6); mg(.8, 1.55, -.35, 1.4, shield=True); sight(-.7, .98, .1, .58, .46, .55, glass='#7a2f3e'); bx(.8, .05, .8, C, 0, .985, -1.3); basket(2.6, .45, .45, 0, .25, -2.25); aerial(1.3, .9, -1.6, 2.2); aerial(-1.3, .9, -1.6, 1.7)
    elif army == 'russia':
        t = truck(L=9.4, W=2.8, axles=(3.5, 2, -1.7, -3.2)); l = 5.6; z = t.back - .1 - l / 2; b = t.bed; bx(2.7, 1.5, l, None, 0, b + .1, z, ch=.05); [bx(2.76, 1.54, .07, HUB, 0, b + .08, z + q * l / 2.02) for q in two]; [bx(.05, 1.4, .06, HUB, s * 1.36, b + .14, z - l / 2 + i * l / 6) for s in two for i in range(1, 6)]
        for s in two: flash(1.5, .3, s * 1.39, b + 1.35, z + .8, s); bx(.04, .5, .8, '#23292b', s * 1.36, b + .75, z - 1.4); aerial(s * 1.2, b + 1.55, z + 2.5, 3); jack(s * 1.2, 1, z - 1.0 if False else -4.4, s)
        bx(1, .35, .9, DARK, .6, b + 1.6, z - 1.9); grille(.8, .7, .6, b + 1.93, z - 1.9, 5); bx(.8, 1.1, .05, DARK, 0, b + .2, z - l / 2 - .02); aircon(-.6, b + 1.6, z - 1.9) if False else None; cyl(.2, .5, HUB, -.7, b + 1.6, z - 2.0, 'y', 12); m = 3.9
        yield (0, b + 1.6, z + .3); turn([(.7, 0), (.7, .1), (.6, .3), (0, .3)], DARK, n=20, k=GRAIN); c = [(-1, -1), (1, -1), (1, 1), (-1, 1)]; W = lambda q: .35 - .2 * q
        for i in range(5):
            for j in range(4): (a, e), (g, h) = c[j], c[(j + 1) % 4]; u, v = i / 5, (i + 1) / 5; f = lambda p, q: (p[0] * W(q), .2 + (m - .2) * q, p[1] * W(q)); rod(f((a, e), u), f((a, e), v), .035, STEEL, 5); rod(f((a, e), u), f((g, h), v), .02, STEEL, 4); rod(f((a, e), v), f((g, h), v), .02, STEEL, 4)
        bx(3.6, .16, .16, STEEL, 0, m - .08, 0); [panel(.95, 1.5, m, .22, 0, '#a4aa98', x=s * 1.35) for s in two]; radar(.7, m + .1, .2, DARK); aerial(0, m, 0, 1.7); [rod((s * 1.8, m, 0), (s * .1, m - 1.0, 0), .025, STEEL, 4) for s in two]
    elif army == 'israel':
        t = truck(L=9.4, W=2.9, axles=(3.4, 1.9, -1.8, -3.3)); b = t.bed; bx(2.6, 1.25, 1.2, None, 0, b + .06, t.back - .75, ch=.04); bx(.7, .9, .03, DARK, .5, b + .15, t.back - 1.36); panel(1.7, 1.15, b + 2.0, t.back - .75, -.35, '#d7d6c8'); [rod((s * .5, b + 1.2, t.back - .9), (s * .5, b + 1.9, t.back - .85), .05, STEEL, 6) for s in two]; mount(t, -2.6, 1); [jack(s * 1.25, 1, q, s) for s in two for q in (-4.5, .3)]; yield (0, b + .3, -2.4)
        bx(2.4, .36, 2.6, DARK, 0, .03, -.3, ch=.05); [(rod((s * .85, .3, .8), (s * .85, 1.3, .5), .12, HUB, 8), rod((s * .85, 1.3, .5), (s * .85, 2, .25), .075, '#c9ccc4', 8)) for s in two]; ramps(.3, -1.6, -.6, 1.15, .9)
        with tilt(1, 0, 1.2, -1.1): pod(2.9, 2.1, 3.9, 4, 3, r=.28, lids='#d0ccb2', ribs=4); [flash(1.2, .55, s * 1.48, .3, 2.5, s) for s in two]
    elif army == 'ukraine':
        W = 2.1; loft([(2.7, .75), (2.6, 1.15), (1.2, 1.4), (-.6, 1.4), (-2.7, 1.25), (-2.7, .7)], W, bev=.05); loft([(1.25, 1.35), (.5, 2.15), (-.5, 2.15), (-.6, 1.2)], W * .94, bev=.05); a = math.atan2(-.75, .8)
        with at(0, 1.38, 1.22, 0, a): [bx(.86, .78, .03, GLASS, s * .46, .14, .02, ch=.01) for s in two]
        for s in two:
            bx(.03, .48, .8, GLASS, s * W * .472, 1.55, .0, ch=.01); [bx(.03, .9, .025, DARK, s * W * .5, .85, q, ch=0) for q in (-.55, .6)]; lampbox(s * .75, 1.02, 2.66); [cyl(.06, .05, '#d0402a', s * .4, 1.0, -2.75, n=8)]
            for z in (1.75, -1.75): wheel(.68, .5, s * 1.2, .68, z, s); guard(s * 1.2, z, .68, .55, .35, pi - .35); rod((s * .5, .8, z), (s * 1.1, .7, z), .06, STEEL, 6); rod((s * .85, .75, z), (s * .8, 1.35, z), .07, '#c9a227', 7)
            for q in (-.75, -2.6): rod((s * .95, 1.25, q), (s * .95, 2.65, q - .1), .04, STEEL, 6)
            rod((s * .95, 1.3, -.8), (s * .95, 2.6, -2.65), .022, STEEL, 4); cyl(.16, .8, '#5f6142', s * .86, 1.5, -1.2, 'z', 8, c=.05)
        pipe([(-.9, .7, 2.75), (-.9, 1.05, 2.95), (.9, 1.05, 2.95), (.9, .7, 2.75)], .045, STEEL, 7); [rod((-.95 + i * .47, .75, 2.9), (-.95 + i * .47, 1.05, 2.95), .025, STEEL, 5) for i in range(1, 4)]; cyl(.12, .5, GUN, -.25, .72, 2.86, 'x', 10)
        for y in (1.85, 2.62): bx(2.0, .05, 1.9, DARK, 0, y, -1.7); [bx(2.06, .1, .06, STEEL, 0, y - .02, -1.7 + q * .95) for q in two]
        for x in (-.52, .52):
            for z in (-1.22, -2.2):
                with at(x, 2.69, z):
                    bx(.24, .13, .46, '#26292b', 0, .06, 0, ch=.03); cyl(.07, .42, '#6f7440', 0, .02, -.1, n=9); bx(.16, .05, .2, C, 0, .19, 0); cyl(.045, .05, '#11151a', 0, .12, .22, n=8)
                    for i in range(4): e, f = (1 if i & 1 else -1) * .34, (1 if i & 2 else -1) * .34; rod((0, .13, 0), (e, .14, f), .022, '#3b3f42', 5); cyl(.05, .09, GUN, e, .11, f, 'y', 8); bx(.36, .008, .04, '#aeb5b6', e, .205, f, ry=i * .7 + .4, ch=0)
        [bx(.6, .4, .5, '#7d6a42', q * .4, 1.42, -1.9, k=WOOD) for q in two]; [pack(q * .5, 1.9, -1.7 + q * .3, .6, .4, .6) for q in two]; aerial(.8, 2.1, -.3, 2.8); aerial(-.8, 2.1, -.3, 2.2); bx(1, .03, .45, C, 0, 2.14, 0); bx(1.2, .09, .1, GUN, 0, 2.16, .42); [bx(.2, .07, .02, LAMP, (i - 1.5) * .28, 2.17, .48, ch=0) for i in range(4)]
        cyl(.34, .2, '#2a2a28', .0, 1.9, -2.75, 'z', 14) if False else None

def dozer():
    if army == 'iran': return
    if army == 'china':
        R, D, W = '#c23a22', '#5a2a20', '#e8e0cc'
        for s in two: [(wheel(.95, .7, s * 1.33, .95, z, s, W), guard(s * 1.33, z, .95, .74, .3, pi - .3, R)) for z in (1.35, -1.75)]
        loft([(-3.35, .85), (-.5, .85), (-.5, 1.75), (-1.2, 2.2), (-3.1, 2.15), (-3.35, 1.8)], 1.75, R, bev=.07); bx(1.9, .55, .4, '#3b3c3a', 0, .8, -3.4, ch=.06); [bx(1.4, .06, .06, '#2c2d2b', 0, 1.35 + i * .13, -3.36, ch=0) for i in range(5)]
        for s in two: [bx(.03, .05, 1.1, '#2c2d2b', s * .88, 1.35 + i * .13, -2.3, ch=0) for i in range(4)]; bx(.03, .24, 1.2, W, s * .885, 1.88, -2.2); bx(.18, .1, .05, RED, s * .7, 1.8, -3.28)
        bx(.7, .8, .9, D, 0, .75, -.1); cyl(.2, 1.1, STEEL, 0, .6, 0, 'y', 12); loft([(.3, .8), (2.1, .8), (2.1, 1.5), (.9, 1.95), (.3, 1.95)], 1.4, R, bev=.06)
        loft([(-1.35, 2.05), (.3, 1.75), (.45, 2.5), (.12, 3.45), (-1.25, 3.45)], 1.5, W, bev=.06); bx(1.75, .14, 1.8, C, 0, 3.46, -.55, ch=.05)
        with at(0, 2.5, .455, 0, -.33): bx(1.25, .85, .03, GLASS, 0, .05, .005, ch=.01); rod((.1, .1, .04), (.4, .6, .04), .014, '#151617', 4)
        for s in two:
            bx(.03, .85, 1.05, GLASS, s * .752, 2.48, -.55, ch=.01); bx(.035, 1.5, .03, D, s * .755, 1.95, -.02, ch=0); lampbox(s * .55, 3.66, .28); [bx(.4, .05, .3, STEEL, s * 1.0, .7 + i * .4, -.35, ch=.01) for i in range(3)]; rail([(s * 1.05, 1.95, -.9), (s * 1.05, 1.95, -3.0)], .6, '#c9a227') if s < 0 else None
            pipe([(s * .62, 1.9, .9), (s * .75, 2.2, 2.4), (s * .8, .75, 3.45)], .15, D, 8, .3); cyl(.17, .3, STEEL, s * .8 - .15, .8, 3.4, 'x', 12); rod((s * .3, 1.3, 1.2), (s * .52, 1.65, 1.9), .1, D, 8); rod((s * .52, 1.65, 1.9), (s * .7, 1.95, 2.5), .055, '#d5d8d2', 8)
        w = 3.4; [solid([(q * w / 2, y + b, z + a) for q in two for (y, z) in e for a, b in ((0, 0), (-.02, .07))], R, bev=.01) for e in (((.1, 4.45), (.12, 3.25)), ((.12, 3.25), (1.35, 3.15)), ((1.35, 3.15), (1.72, 3.65)))]; [solid([(s * w / 2 + e, y, z) for e in (-.04, .04) for y, z in ((.12, 3.2), (.12, 4.45), (1.7, 3.68), (1.35, 3.15))], D, bev=.01) for s in two]; [solid([(x + e, y, z) for e in (-.07, .07) for y, z in ((.07, 4.35), (.17, 4.35), (.1, 4.75))], '#c9ccc4', bev=0) for x in np.linspace(-1.5, 1.5, 7)]
        cyl(.08, .75, GUN, .55, 2.15, -2.4, 'y', 9); cyl(.16, .3, GUN, -.4, 2.15, -2.3, 'y', 12); ball(.09, '#e08a2a', -.5, 3.68, -.9, 8)
    else:
        Y, D = '#d99a24', '#8d6418'; globals()['HUB_'] = HUB; import vehicles as v; h0 = v.HUB; v.HUB = Y; tracks(1.25, .68, 5, 1.1, 6, 0); v.HUB = h0
        loft([(-2.3, .6), (2.1, .6), (2.15, 1.5), (.2, 1.75), (-2.3, 1.75)], 1.68, Y, bev=.06); [bx(1.4, .06, .06, '#2c2d2b', 0, .75 + i * .13, 2.14, ch=0) for i in range(6)]
        for s in two: [bx(.03, .05, 1.2, '#2c2d2b', s * .85, 1.1 + i * .11, 1.2, ch=0) for i in range(4)]; bx(.62, .06, 2.6, Y, s * 1.2, 1.14, -.9, ch=.02); bx(.03, .22, .9, '#2c2d2b', s * .85, 1.45, -.4)
        loft([(-1.75, 1.7), (.25, 1.7), (.05, 2.95), (-1.6, 2.95)], 1.62, '#e3b04a', bev=.06); bx(1.9, .14, 2.0, C, 0, 2.97, -.78, ch=.05)
        with at(0, 1.8, .24, 0, -.158): bx(1.3, .95, .03, GLASS, 0, .06, .005, ch=.01); rod((-.1, .1, .04), (.3, .7, .04), .014, '#151617', 4)
        with at(0, 1.8, -1.735, 0, .119): bx(1.2, .85, .03, GLASS, 0, .1, -.01, ch=.01)
        for s in two:
            [bx(.03, .8, .72, GLASS, s * .812, 1.98, q, ch=.01) for q in (-.38, -1.18)]; bx(.04, .05, .2, STEEL, s * .83, 1.85, -.6); lampbox(s * .55, 3.18, .15); lampbox(s * .55, 1.62, 2.1) if False else bx(.24, .16, .05, LAMP, s * .55, 1.36, 2.16, ch=.01)
            solid([(s * (1.68 + e), y, z) for e in (-.09, .09) for y, z in ((.5, -.3), (.78, -.3), (.62, 2.9), (.9, 2.9))], D, bev=.02); cyl(.17, .24, STEEL, s * 1.68 - .12, .64, -.25, 'x', 12); rod((s * .72, 1.35, 1.7), (s * .85, 1.2, 2.3), .09, D, 8); rod((s * .85, 1.2, 2.3), (s * 1.0, 1.0, 2.95), .05, '#d5d8d2', 8)
        q = np.linspace(0, 1, 7); f = [(3.18 - .34 * math.sin(a * pi), .1 + 1.42 * a) for a in q]                               # curved blade
        for a, b in zip(f, f[1:]): solid([(e * 1.85, y, z + g) for e in two for z, y in (a, b) for g in (0, -.09)], Y, bev=0)
        for s in two: solid([(s * 1.85 + e, y, z) for e in (-.04, .04) for y, z in ((.1, 3.22), (.1, 2.8), (1.5, 2.8), (1.5, 3.2))], D, bev=.01)
        bx(3.7, .16, .06, '#c9ccc4', 0, .06, 3.2, ch=.01); bolts([(x, .16, 3.24) for x in np.linspace(-1.7, 1.7, 9)], 'z'); [bx(3.5, .1, .1, D, 0, y, 2.72) for y in (.4, 1.1)]
        cyl(.07, .7, GUN, .5, 1.72, 1.0, 'y', 9); cyl(.14, .26, GUN, -.45, 1.7, .9, 'y', 12); bx(.5, .3, 1.0, D, 0, .75, -2.7); bx(1.9, .22, .22, D, 0, .95, -3.15); [solid([(x + e, y, z) for e in (-.06, .06) for y, z in ((1.35, -3.3), (1.35, -3.05), (.25, -3.4), (.12, -3.2), (.5, -3.08))], '#4a4b48', bev=.01) for x in (-.7, 0, .7)]; ball(.09, '#e08a2a', .6, 3.16, -1.3, 8)
    return; yield
