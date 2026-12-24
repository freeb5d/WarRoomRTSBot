"""Explosions as thrown lobes of smoke: every lobe flies out, is braked by the air, swells, rises, cools and thins. Rounded cells make its skin billow.
field(name, t, S, H, res) -> density, flame (heat) and dust (0 soot, 1 earth) on a grid S x S x H metres."""
import numpy as np
from scipy.spatial import cKDTree
from scipy.ndimage import map_coordinates
R = np.random.default_rng(5); U = R.uniform; pi = np.pi


def cells(n=96):
    g = (np.stack(np.meshgrid(*[np.arange(n)] * 3, indexing='ij'), -1).reshape(-1, 3) + .5) / n; out = 0
    for c, w in ((3, .5), (6, .3), (12, .2)):
        p = (np.stack(np.meshgrid(*[np.arange(c)] * 3, indexing='ij'), -1).reshape(-1, 3) + R.random((c ** 3, 3))) / c; out = out + w * (1 - np.clip(cKDTree(p, boxsize=1).query(g % 1, workers=-1)[0] * c / .95, 0, 1))
    out = out.reshape(n, n, n); return ((out - out.mean()) / out.std() * .25).astype(np.float32)
NOISE = cells(); L = []
def lobe(p, v, tau, r0, r1, grow=.35, born=0., heat=0., cool=.5, life=3., rho=1., dust=0., rise=0., g=0., flat=1., amp=.55): L.append(dict(p=np.array(p, float), v=np.array(v, float), tau=tau, r0=r0, r1=r1, grow=grow, born=born, heat=heat, cool=cool, life=life, rho=rho, dust=dust, rise=rise, g=g, flat=flat, amp=amp, o=R.random(3), spin=U(-.05, .05, 3)))
def way(lo, hi): a, e = U(0, 2 * pi), U(lo, hi); return np.array([np.cos(a) * np.cos(e), np.sin(a) * np.cos(e), np.sin(e)])


def make(name):
    if name == 'blast':
        for i in range(120): d = way(-.05, 1.5); far = U(0, 1) ** .6 * 3.1; lobe(d * .25 + [0, 0, .5], d * far / .16, .16, .3, U(.42, .85), .2, U(0, .06), U(.75, 1.15), U(.3, .95), U(2.2, 4.2), 1, U(0, .3) ** 2, U(.45, 1.2), amp=.75)
        for i in range(13):  # burning pieces that draw arms of smoke
            d = way(.35, 1.25); far = U(3.2, 4.9)
            for k in np.linspace(.3, 1, 9): lobe(d * .3 + [0, 0, .4], d * far * k / .22, .22, .13, U(.2, .34) * (1.25 - .6 * k), .3, .02 * k, .95 * k, .22, U(1., 1.9), .9, .15, .2, g=1.1 * k * k)
        for i in range(26): a = i * 2.4; far = U(1.6, 3.5); lobe((np.cos(a) * .6, np.sin(a) * .6, .12), (np.cos(a) * far / .3, np.sin(a) * far / .3, .3), .3, .3, U(.45, .85), .5, U(0, .06), 0, 1, U(1.4, 2.8), .5, 1, .1, flat=.55)
    if name == 'burst':
        for i in range(22):  # earth thrown up in spikes that fall back
            d = way(.75, 1.5); far = U(2.2, 5.)
            for k in np.linspace(.12, 1, 10): lobe(d * .2, d * far * k / .3, .3, .12, U(.2, .4) * (1.3 - .75 * k), .3, .015 * k, 0, 1, U(.8, 1.6) * (1.2 - .4 * k), 1.1, U(0, .35), 0, g=2.6 * k, amp=.7)
        for i in range(45): d = way(.1, 1.4); far = U(.4, 2.); lobe(d * .2 + [0, 0, .2], d * far / .25, .25, .25, U(.45, .8), .3, U(0, .06), .7 if i < 5 else 0, .07, U(1.1, 2.3), .8, U(.4, .9), .25)
        for i in range(20): a = i * 2.4; far = U(1.2, 2.9); lobe((np.cos(a) * .4, np.sin(a) * .4, .1), (np.cos(a) * far / .3, np.sin(a) * far / .3, .2), .3, .22, U(.35, .65), .5, 0, 0, 1, U(1.2, 2.2), .5, 1, .1, flat=.55)
    if name == 'fire':  # everything is born again after one round, so it burns for ever
        for i in range(120): a, q = U(0, 6.3), U() ** .7; k = 1 - .65 * q; lobe((np.cos(a) * 1.1 * q, np.sin(a) * 1.1 * q, .1), (-np.cos(a) * .5 * q, -np.sin(a) * .5 * q, U(2.6, 4.6) * k), 1.2, U(.3, .5), U(.06, .16), .5, U(0, 2.4), U(.7, 1.05), U(.35, .7) * k, U(.6, 1.25) * k, .3, flat=1.7, amp=.8)
        for i in range(34): a, q = U(0, 6.3), U(0, .5); lobe((np.cos(a) * q, np.sin(a) * q, U(1.3, 2.1)), (U(.1, .5), U(-.2, .2), U(1.6, 2.3)), 2., .25, U(.65, 1.05), .9, U(0, 2.4), 0, 1, U(1.4, 2.3), .42)
    if name == 'collapse':
        for i in range(95):  # rolls out along the ground from the foot of the walls
            a = i * 2.39996; u = U(); b = 1.3 * U() ** 1.8; far = U(.8, 4.); lobe((np.cos(a) * 1.7, np.sin(a) * 1.7, U(.1, .7)), (np.cos(a) * far / 1.1, np.sin(a) * far / 1.1, U(0, .4)), 1.1, .3, U(.65, 1.3), .9, b, 0, 1, U(3, 5.4), .75, U(.3, 1), U(.04, .2), flat=.75)
        for i in range(40): a, r = U(0, 6.3), 1.6 * U() ** .5; lobe((np.cos(a) * r, np.sin(a) * r, U(.6, 2.4)), (np.cos(a) * .7, np.sin(a) * .7, U(-1, .8)), 1., .4, U(.7, 1.25), .8, U(0, 1.), 0, 1, U(2.6, 5), .8, U(0, .7), U(.1, .35))
    if name == 'mushroom':
        for i in range(70):  # cap: a ring that climbs and widens
            a = i * 2.39996; w = U(0, 1) ** .6; lobe((np.cos(a) * .5 * w, np.sin(a) * .5 * w, 1.1 + U(-.3, .5)), (np.cos(a) * w * 3.1 / 1.7, np.sin(a) * w * 3.1 / 1.7, (6.6 + 1.5 * (1 - w ** 2) + U(-.7, .5)) / 1.7), 1.7, .75, U(1.2, 1.75), .9, U(0, .1), U(.85, 1.2), U(.9, 1.9), U(5, 8), 1, 0, .12)
        for i in range(48): a, b, r = U(0, 6.3), U(.1, 2.6), .55; k = U(.3, 1); lobe((np.cos(a) * r, np.sin(a) * r, .3), (np.cos(a) * .15, np.sin(a) * .15, 6.6 * k / 1.8), 1.8, .5, U(.6, .95), 1, b, .8 * (b < 1.2), .7, U(4, 7), .9, .5 * (1 - k), .08)
        for i in range(60): a = i * 2.4; far = U(1.6, 4.6); lobe((np.cos(a) * .8, np.sin(a) * .8, .2), (np.cos(a) * far / .7, np.sin(a) * far / .7, .2), .7, .45, U(.7, 1.2), 1, U(0, .3), .6 * (i < 14), .2, U(3, 6), .6, 1, .08, flat=.6)


def field(name, t, S, H, res):
    if not L: make(name)
    h = S / res; n = np.array([res, res, int(round(H / h))]); D, F, M = (np.zeros(n, np.float32) for _ in range(3)); W = np.zeros(n, np.float32) + 1e-6; org = np.array([-S / 2, -S / 2, 0])
    for l in L:
        u = (t - l['born']) % 2.4 if name == 'fire' else t - l['born']
        if u <= 0 or u >= l['life']: continue
        c = l['p'] + l['v'] * l['tau'] * (1 - np.exp(-u / l['tau'])) + [0, 0, l['rise'] * u ** .85 - l['g'] * u * u]; r = l['r0'] + (l['r1'] - l['r0']) * (1 - np.exp(-u / l['grow'])) + .05 * u; f = np.array([1, 1, l['flat']]); c[2] = max(c[2], .1)
        lo = np.maximum(((c - r * f * 1.6 - org) / h).astype(int), 0); hi = np.minimum(((c + r * f * 1.6 - org) / h).astype(int) + 2, n)
        if (hi <= lo).any(): continue
        q = [((np.arange(a, b) + .5) * h + o - cc) / (r * ff) for a, b, o, cc, ff in zip(lo, hi, org, c, f)]; X = np.stack(np.meshgrid(*q, indexing='ij')); d = np.sqrt((X ** 2).sum(0)); age = u / l['life']
        z = map_coordinates(NOISE, (X * .27 + (l['o'] + l['spin'] * u)[:, None, None, None]) * 96, order=1, mode='grid-wrap'); body = 1 - d + l['amp'] * z * (1 + .5 * age); k = np.clip(body / (.16 + .75 * age ** 1.3), 0, 1); k = k * k * (3 - 2 * k)
        den = k * l['rho'] * (1 - age) ** 1.2; s = tuple(slice(a, b) for a, b in zip(lo, hi)); D[s] = np.maximum(D[s], den) + .15 * np.minimum(D[s], den); M[s] += den * l['dust']; W[s] += den
        if l['heat']: F[s] = np.maximum(F[s], k * np.clip(l['heat'] * np.exp(-(u / l['cool']) ** 1.4) * (1.55 - .75 * d - .5 * z), 0, 1.0))
    return dict(density=np.minimum(D, 1.3), flame=np.where(F > .02, F, 0), dust=M / W * (D > 1e-4))
if __name__ == '__main__':
    import sys
    for n, S, H in (('blast', 10, 10), ('burst', 9, 9), ('collapse', 14, 7.7), ('mushroom', 12, 15)): L.clear(); g = field(n, .5, S, H, 48); assert g['density'].max() > .3 and np.isfinite(g['density']).all() and g['dust'].max() <= 1.001; print(n, {k: (v.shape, float(v.max())) for k, v in g.items()})
