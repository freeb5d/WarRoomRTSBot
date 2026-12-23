"""The six fictional commanders: face parameters and hair."""
from kit import *

def crop(hexc, line=HAIRLINE, shift=0, n=5000, L=.05, r=.011, lift=.05, d=(0, .5, .6)):
    def go(F, f, root):
        R = roots(F, f, n, line, shift); D = np.array(d)
        tubes('hair', comb(f, R, lambda p: np.tile(D, (len(p), 1)), 5, L, lambda t: lift * t, r, .35), shades(hexc), root, 1)
    return go
def swept(hexc, d, n=5200, steps=12, step=.085, lift=.07, r=.0085, line=HAIRLINE, bun=None, jitter=.10):
    """combed hair: d is a direction or, with bun, the point all strands run to"""
    def go(F, f, root):
        R = roots(F, f, n, line); D = np.array(d, np.float32)
        way = (lambda p: (D - p) / (np.linalg.norm(D - p, axis=1, keepdims=True) + 1e-6)) if bun else (lambda p: np.tile(D, (len(p), 1)) + np.stack([np.sign(p[:, 0]) * .15, 0 * p[:, 0], -.55 * smooth(.45, .8, np.abs(p[:, 0]))], -1))
        st = comb(f, R, way, steps, step, lambda t: .012 + lift * np.sin(np.pi * min(t * 1.15, 1) ** .7), r, jitter)
        m = shades(hexc); tubes('hair', st, m, root, 1)
        if bun:
            a = rng.uniform(0, 6.3, 420); pts = []
            for k in a:
                u = np.linspace(0, 1, 14); q = k + u * 3.4; h = rng.uniform(-.8, .8); s = np.sqrt(1 - h * h) * np.sin(np.pi * (.12 + .76 * u)) ** .35
                pts.append((D + bun * np.stack([s * np.cos(q), h + .25 * np.sin(q), s * np.sin(q)], -1), .02 * np.sin(np.pi * (.05 + .9 * u))))
            tubes('bun', pts, m, root, 1)
    return go
def curly(hexc, n=620):
    def go(F, f, root):
        R = roots(F, f, n); vol = lambda p: su(f(p), ell(p, (0, -.22, .22), (.93, .92, .98)), .1)
        way = lambda p: np.stack([np.sign(p[:, 0]) * (.55 + .4 * (p[:, 1] > .2)), -.25 - .2 * p[:, 1], -.35 - .8 * smooth(.35, .75, np.abs(p[:, 0]))], -1)
        st = comb(f, R, way, 9, .115, lambda t: .05 + .17 * min(1, t * 2.5), .024, .35)
        tubes('hair', curl(st, .042, 4), shades(hexc), root, 1)
    return go
def braided(hexc):
    base = swept(hexc, (0, -.98, -.35), n=6000, steps=11, lift=.05, r=.0075, bun=.17, jitter=.07)
    def go(F, f, root):
        base(F, f, root); m = shades(hexc)
        t = np.linspace(0, 1, 90); y = np.interp(t, [0, .25, .5, 1], [-.75, -.30, .30, .74]); x = np.interp(t, [0, .25, .5, 1], [.25, .58, .66, .60]); z = np.interp(t, [0, .25, .5, 1], [-.45, -.85, -1.25, -2.3])
        k = np.hanning(9); k /= k.sum(); x, y, z = [np.convolve(np.pad(c, 4, 'edge'), k, 'valid') for c in (x, y, z)]
        st = []
        for s in range(3):
            q = t * 2 * np.pi * 5 + s * 2 * np.pi / 3; w = .085 * (1 - .35 * t)
            for _ in range(26):
                o = rng.normal(0, .3, 2)
                st.append((np.stack([x + np.sin(q) * w + o[0] * w, y + np.sin(2 * q) * w * .55 + o[1] * w, z], -1), np.full(90, .017)))
        # loose strands at the temple
        tubes('braid', st, m, root, 1)
        loose = []
        for sx in (1, -1):
            for _ in range(16):
                u = np.linspace(0, 1, 16); j = rng.normal(0, .025, 3)
                loose.append((np.stack([sx * (.60 + .16 * np.sin(u * 2.6) + j[0]), .42 - .1 * u + j[1], .52 - 1.15 * u + j[2]], -1), .008 * (1 - u ** 3) + .001))
        tubes('loose', loose, m, root, 1)
    return go
def groom(hair, brow, bhex=None):
    def go(F, f, root): hair(F, f, root); brows(F, f, root, shades(bhex or F['hair'], .5, name='brow'), **brow)
    return go

def beard(hexc, L=.15, n=9000):
    """full beard and moustache: short strands combed down the jaw"""
    def go(F, f, root):
        p = rng.normal(0, 1, (n * 9, 3)); p = (p / np.linalg.norm(p, axis=1, keepdims=True) * np.array([1.0, 1.1, .9]) + np.array([0, .15, -.6])).astype(np.float32)
        for _ in range(30): p -= grad(f, p) * np.clip(f(p), -.1, .1)[:, None]
        x, y, z = (mirror(p) / np.array([F['wide'], 1, F['tall']], np.float32)).T; mz = -.63 + F['chinz'] * .3
        top = np.interp(y, [-.12, .1, .35, .55, .7, .85], [-.02, -.30, -.50, -.54, -.50, -.45]) + rng.normal(0, .02, len(z))
        lips = (x < .27 * F['mw'] + .01) & (z < mz + .075) & (z > mz - .115)
        ok = (np.abs(f(p)) < .02) & (z < top) & ~lips & (y > -.12) & (z > np.interp(y, [-.1, .2, .5], [-.75, -1.05, -1.25]))
        R = p[ok][:n]; print('BEARD', ok.sum())
        way = lambda q: np.stack([q[:, 0] * .35 * (q[:, 2] > -.6), 0 * q[:, 0] - .05, -np.ones(len(q))], -1)
        tubes('beard', comb(f, R, way, 6, L / 5, lambda t: .008 + .05 * t, .0062, .3), shades(hexc, .6, name='beard'), root, 1)
    return go
def both_(*fs):
    def go(*a):
        for f in fs: f(*a)
    return go

PEOPLE = {
 'iran': dict(face=dict(wide=.96, tall=1.04, jw=.47, chin=.12, fat=0., cheek=1.1, brow=1.1, np=.05, hump=.045, nl=-.045, nr=1.0, nw=1.02, eye=.86, open=.80, low=.85, fold=.3, bags=.35,
      lu=.75, ll=.9, mw=.98, mc=0., skin='#bd8a64', lip='#8f5548', iris='#3b2413', hair='#17120f', stubble=.75),
      groom=groom(both_(swept('#1b1512', (.30, -1, .3), n=7000, lift=.09), beard('#1a1411')), dict(thick=1.35, arch=.03, inner=-.045, drop=-.02, n=190))),
 'usa': dict(face=dict(wide=.96, tall=1.0, skull=.98, jw=.345, jz=.07, chin=.07, chinz=.06, cheek=1.15, brow=.65, nw=1.18, nr=1.04, nl=.03, np=-.04, eye=.92, open=.88, tilt=.03, lu=1.25, ll=1.25, mw=1.0, mc=.15,
      fold=0, bags=.05, neck=.34, ear=.9, skin='#80503a', lip='#7a3b38', iris='#2c1a0d', hair='#120d0b', lash=1.4),
      groom=groom(swept('#15100d', (0, -.62, .98), n=7500, steps=14, step=.1, lift=.012, r=.0065, bun=.34, jitter=.04), dict(thick=.75, arch=.05, inner=-.035, drop=-.02))),
 'china': dict(face=dict(wide=1.05, tall=1.0, skull=1.0, jw=.43, jz=0., chin=.13, fat=.15, cheek=1.35, brow=.55, nw=1.18, nr=.98, np=-.09, hump=-.045, eye=.90, open=.44, low=.52, tilt=.036, hood=1.,
      lu=.85, ll=.95, mw=1.0, mc=0., fold=.1, bags=.15, neck=.47, skin='#d6a77c', lip='#a5665a', iris='#22130a', hair='#15110f', stubble=.05, lash=.75),
      groom=groom(crop('#1a1512', n=11000, L=.03, r=.006, lift=.02), dict(thick=1.05, arch=.02, inner=-.045, drop=-.03, n=130))),
 'russia': dict(face=dict(wide=1.0, tall=1.05, jw=.46, jz=-.05, chin=.14, chinz=-.04, fat=.15, cheek=1.0, brow=1.35, nw=1.05, nr=1.08, np=.03, nl=-.03, eye=.86, open=.70, low=.8, tilt=-.006, hood=.5,
      lu=.6, ll=.8, mw=1.05, mc=-.05, fold=.35, bags=.5, neck=.48, ear=1.08, skin='#dcab93', lip='#a86f66', iris='#5f8db3', hair='#b9b5ae', stubble=.15),
      groom=groom(crop('#b4b0aa', n=11000, L=.03, r=.006, lift=.02), dict(thick=1.35, arch=.02, inner=-.05, drop=-.03, n=170))),
 'israel': dict(face=dict(wide=.95, tall=1.02, jw=.34, jz=.07, chin=.065, chinz=.06, chiny=.02, cheek=1.1, brow=.75, nw=.95, nr=.9, nl=-.01, hump=.02, eye=.94, open=.86, tilt=.018, lu=1.0, ll=1.1, mw=.98, mc=.08, fold=0, bags=.05,
      neck=.33, ear=.92, skin='#cf9b76', lip='#a9574f', iris='#6b5a2c', hair='#3a2418', lash=1.35),
      groom=groom(curly('#4a2c1c', n=1050), dict(thick=.75, arch=.045, inner=-.035, drop=-.02))),
 'ukraine': dict(face=dict(wide=.95, tall=.99, skull=1.0, jw=.33, jz=.08, chin=.06, chinz=.08, fat=0., cheek=1.1, brow=.6, nw=.9, nr=.85, nl=.03, np=-.03, hump=-.025, eye=.98, open=.90, tilt=.022,
      lu=1.0, ll=1.15, mw=.94, mc=.06, fold=0, bags=0, neck=.32, ear=.9, skin='#e8bca2', lip='#c26c64', iris='#2f7fd0', hair='#b98a4e', lash=1.3),
      groom=groom(braided('#c0924f'), dict(thick=.75, arch=.05, inner=-.03, drop=-.02))),
}

# head turn in radians (+ is towards the viewer's right), tilt, and how far the eyes come back to the camera
POSE = dict(iran=(-.20, 0), usa=(.20, -.02), china=(-.12, 0), russia=(.20, 0), israel=(-.20, .03), ukraine=(.18, -.03))
