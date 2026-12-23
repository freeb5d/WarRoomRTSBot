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

PEOPLE = {
 'iran': dict(face=dict(wide=.95, tall=1.05, jw=.47, chin=.10, fat=-.28, cheek=1.15, brow=1.15, np=.05, hump=.025, nl=-.02, nr=1.0, nw=1.05, open=.86, fold=.45, bags=.45,
      lu=.8, ll=.9, mc=-.1, skin='#c08a63', lip='#99584a', iris='#4a2f1a', hair='#17120f', stubble=.42),
      groom=groom(swept('#1b1512', (.25, -1, .3), lift=.06), dict(thick=1.25, arch=.03, inner=-.035))),
 'usa': dict(face=dict(wide=.97, tall=.99, skull=.98, jw=.45, chin=.09, cheek=1.25, brow=.75, nw=1.22, nr=1.08, nl=.03, np=-.05, eye=1.08, open=1.0, tilt=.03, lu=1.35, ll=1.3, mw=1.05, mc=.8,
      fold=.15, bags=.1, neck=.34, ear=.9, skin='#7d4c33', lip='#7c3a38', iris='#33200f', hair='#120d0b', lash=1.5),
      groom=groom(swept('#15100d', (0, -.62, .98), n=6500, steps=14, step=.1, lift=.012, r=.0065, bun=.34, jitter=.04), dict(thick=.85, arch=.06))),
 'china': dict(face=dict(wide=1.08, tall=.97, skull=1.0, jw=.51, jz=-.06, chin=.19, fat=.7, cheek=1.2, brow=.95, nw=1.25, nr=1.1, np=-.06, hump=-.02, eye=.98, open=.72, low=.8, tilt=.025, hood=1.,
      lu=.8, ll=.95, mw=1.1, mc=-.25, fold=.6, bags=.6, neck=.52, skin='#cf9b72', lip='#a1604f', iris='#2c1a10', hair='#3b3836', stubble=.1),
      groom=groom(crop('#4b4744', n=9000, L=.03, r=.007, lift=.03), dict(thick=1.25, arch=.03, inner=-.045))),
 'russia': dict(face=dict(wide=1.03, tall=1.06, jw=.49, jz=-.10, chin=.16, chinz=-.05, fat=.45, cheek=.95, brow=1.45, nw=1.15, nr=1.2, np=.03, nl=-.04, open=.70, low=.85, tilt=-.008, hood=.6,
      lu=.6, ll=.8, mw=1.12, mc=-.2, fold=1., bags=1., neck=.50, ear=1.12, skin='#dba88f', lip='#a86a60', iris='#5d7f96', hair='#c9c6c2', stubble=.12),
      groom=groom(swept('#c4c1bd', (.12, -1, .35), lift=.12, r=.0085), dict(thick=1.4, arch=.03, inner=-.045, drop=.0))),
 'israel': dict(face=dict(wide=.96, tall=1.02, jw=.45, chin=.10, chiny=.02, cheek=1.05, brow=.8, nw=.95, nr=.88, nl=0, open=.9, tilt=.005, lu=.85, ll=1.0, mw=1.0, mc=.15, fold=.5, bags=.5,
      neck=.34, ear=.92, skin='#d3a07c', lip='#a8564e', iris='#5b6a3c', hair='#4a2c1c', lash=1.2),
      groom=groom(curly('#5a3522'), dict(thick=.85, arch=.045, inner=-.015))),
 'ukraine': dict(face=dict(wide=.96, tall=.97, skull=1.0, jw=.43, chin=.075, chinz=.05, fat=.25, cheek=1.1, brow=.6, nw=.9, nr=.85, nl=.035, np=-.05, hump=-.03, eye=1.12, open=1.05, tilt=.02,
      lu=1.0, ll=1.15, mw=.95, mc=.1, fold=0, bags=0, neck=.32, ear=.9, skin='#e6b79c', lip='#c0695f', iris='#4f8a7a', hair='#a9764a', lash=1.3),
      groom=groom(braided('#a9764a'), dict(thick=.8, arch=.045))),
}

# head turn in radians (+ is towards the viewer's right), tilt, and how far the eyes come back to the camera
POSE = dict(iran=(-.38, .02), usa=(.36, -.05), china=(-.16, .05), russia=(.42, .0), israel=(-.30, .06), ukraine=(.24, -.08))
