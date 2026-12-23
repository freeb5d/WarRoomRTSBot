"""The six fictional commanders: face parameters and hair."""
from kit import *

def crop(hexc, line=HAIRLINE, shift=0, n=5000, L=.05, r=.011, lift=.05, d=(0, .5, .6)):
    def go(F, f, root):
        R = roots(F, f, n, line, shift); D = np.array(d)
        tubes('hair', comb(f, R, lambda p: np.tile(D, (len(p), 1)), 5, L, lambda t: lift * t, r, .35), shades(hexc), root, 1)
    return go
def groom(hair, brow, bhex=None):
    def go(F, f, root): hair(F, f, root); brows(F, f, root, shades(bhex or F['hair'], .5, name='brow'), **brow)
    return go

PEOPLE = {
 'iran': dict(face=dict(wide=.95, tall=1.05, jw=.47, chin=.10, fat=-.5, cheek=1.15, brow=1.15, np=.05, hump=.025, nl=-.02, nr=1.0, nw=1.05, open=.86, fold=.45, bags=.45,
      lu=.8, ll=.9, mc=-.1, skin='#c08a63', lip='#99584a', iris='#4a2f1a', hair='#17120f', stubble=.42),
      groom=groom(crop('#1b1512'), dict(thick=1.3, arch=.03, inner=-.02))),
 'usa': dict(face=dict(wide=.97, tall=.99, skull=.98, jw=.45, chin=.09, cheek=1.25, brow=.75, nw=1.22, nr=1.08, nl=.03, np=-.05, eye=1.12, open=1.0, tilt=.03, lu=1.35, ll=1.3, mw=1.05, mc=.45,
      fold=.15, bags=.1, neck=.34, ear=.9, skin='#7d4c33', lip='#7c3a38', iris='#33200f', hair='#120d0b', lash=1.5),
      groom=groom(crop('#15100d', L=.03), dict(thick=.85, arch=.06))),
 'china': dict(face=dict(wide=1.08, tall=.97, skull=1.0, jw=.60, jz=-.04, chin=.19, fat=.7, cheek=1.2, brow=.95, nw=1.25, nr=1.1, np=-.06, hump=-.02, eye=.98, open=.72, low=.8, tilt=.025, hood=1.,
      lu=.8, ll=.95, mw=1.1, mc=-.25, fold=.6, bags=.6, neck=.52, skin='#cf9b72', lip='#a1604f', iris='#2c1a10', hair='#3b3836', stubble=.1),
      groom=groom(crop('#4b4744', L=.03), dict(thick=1.25, arch=.02, inner=-.015))),
 'russia': dict(face=dict(wide=1.03, tall=1.06, jw=.56, jz=-.08, chin=.16, chinz=-.05, fat=.45, cheek=.95, brow=1.45, nw=1.15, nr=1.2, np=.03, nl=-.04, open=.70, low=.85, tilt=-.022, hood=.6,
      lu=.6, ll=.8, mw=1.12, mc=-.2, fold=1., bags=1., neck=.50, ear=1.12, skin='#dba88f', lip='#a86a60', iris='#5d7f96', hair='#c9c6c2', stubble=.12),
      groom=groom(crop('#b9b6b2'), dict(thick=1.5, arch=.025, drop=.03))),
 'israel': dict(face=dict(wide=.96, tall=1.02, jw=.45, chin=.10, chiny=.02, cheek=1.05, brow=.8, nw=.95, nr=.88, nl=0, open=.9, tilt=.005, lu=.85, ll=1.0, mw=1.0, mc=.15, fold=.5, bags=.5,
      neck=.34, ear=.92, skin='#d3a07c', lip='#a8564e', iris='#5b6a3c', hair='#4a2c1c', lash=1.2),
      groom=groom(crop('#5a3522'), dict(thick=.85, arch=.045))),
 'ukraine': dict(face=dict(wide=.96, tall=.97, skull=1.0, jw=.43, chin=.075, chinz=.05, fat=.25, cheek=1.1, brow=.6, nw=.9, nr=.85, nl=.035, np=-.05, hump=-.03, eye=1.17, open=1.0, tilt=.02,
      lu=1.0, ll=1.15, mw=.95, mc=.1, fold=0, bags=0, neck=.32, ear=.9, skin='#e6b79c', lip='#c0695f', iris='#4f8a7a', hair='#a9764a', lash=1.3),
      groom=groom(crop('#a9764a'), dict(thick=.8, arch=.045))),
}
