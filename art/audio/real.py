"""Battle sounds made from real gunfire (Free Firearms SFX Library, CC0). Big guns and blasts are the same recordings slowed down,
which is how a larger charge sounds: a longer pressure wave and a lower, slower roll of echoes."""
from functools import lru_cache
import numpy as np, soundfile as sf
from scipy import signal
from synth import SR, T, filt, norm, noise, rng
from sfx import at, fade, exp, gas, dirt, sweep, air, wave
from band import fetch, D
G = 'Master Tracks/'


@lru_cache(None)
def shots(path, gap=.7):
    """every single shot in a recording, from 3 ms before the crack to the next one"""
    x, sr = sf.read(fetch('F', G + path + '.wav'), dtype='float64', always_2d=True); x = x.mean(1)
    if sr != SR: g = np.gcd(sr, SR); x = signal.resample_poly(x, SR // g, sr // g)
    x = filt(x, 28); w = int(.004 * SR); n = len(x) // w; e = np.abs(x[:n * w]).reshape(n, w).max(1); on, last = [], -10**9
    for i in np.flatnonzero(e > e.max() * .3):
        if (i - last) * w > gap * SR: on.append(i * w)
        last = i
    out = []
    for a, b in zip(on, on[1:] + [len(x)]):
        a = max(0, a - int(.003 * SR)); y = x[a:min(b - int(.02 * SR), a + 5 * SR)]
        if len(y) > .5 * SR: out.append(y / np.abs(y).max())
    print('GAME', path, len(x) / SR, 's, shots', [round(len(o) / SR, 2) for o in out], flush=True); assert out, path
    return out


def slow(x, k): i = np.arange(0, len(x) - 1, 1 / k); return np.interp(i, np.arange(len(x)), x)
def cut(x, d, out=.3): x = x[:int(d * SR)].copy(); n = min(len(x), int(out * SR)); x[-n:] *= np.cos(np.linspace(0, np.pi / 2, n)) ** 2; return x
def tail(x, hold=.05): return x * np.minimum(1, T(len(x) / SR + 1)[:len(x)] / hold)  # only the echoes, without the crack
def press(x, amount=2.): return np.tanh(amount * norm(x)) / np.tanh(amount)
AK, AKFAR, RIFLE, RIFLEFAR, GUN, GUNFAR = ('AK-47/C_25', 'AK-47/C_28'), 'AK-47/C_17', ('Arisaka/E_22', 'Arisaka/E_25'), 'Arisaka/E_17', ('Charles Daly/H_19', 'Charles Daly/H_21'), 'Charles Daly/H_15'
def clear(x, low=.5, hi=0.): return x - low * filt(x, None, 170) + hi * filt(x, 1800, None)  # small speakers have no bass: less of it, more of what they can play
def one(paths, i): p = paths if isinstance(paths, str) else paths[i % len(paths)]; s = shots(p); return s[(i // (1 if isinstance(paths, str) else len(paths))) % len(s)]


def rifle(v): return fade(press(clear(at(1.4, (0, cut(one(AK, v), 1.3), 1.), (.012, cut(tail(one(AKFAR, v)), 1.3), .7)), .3, 1.6), (8, 5.5, 4)[v]), .5)
def burst(d, n, step, k, seed, far=.3):
    r = np.random.default_rng(seed); parts, t = [], 0.
    for i in range(n): parts.append((t, cut(slow(one(RIFLE if i % 2 else AK, i + seed), k * r.uniform(.97, 1.04)), 1.5 if i == n - 1 else .5, .3), r.uniform(.8, 1.))); t += step * r.uniform(.95, 1.06)
    return fade(press(at(d, *parts, (.03, tail(slow(one(RIFLEFAR, seed), k)), far)), 2.), .7)
def hmg(v): return burst(2., 5, (.105, .118)[v], (1.3, 1.45)[v], v)
def aa(): return burst(2.6, 7, .088, 1.6, 5, .4)


def blast(i, k, d, low, crack=.5, second=.0, roll=.6):
    """k: how much slower than a shotgun; low: the push in the chest, Hz"""
    a, b = one(GUN, i), one(GUNFAR, i); boom = D('boom').play(1).mean(1); boom /= np.abs(boom).max()
    parts = [(0, slow(a, k), 1.), (0, cut(slow(one(RIFLE, i), 1.15), .25, .2), crack), (0, filt(slow(boom, low), None, 260), .75), (.02, tail(slow(b, k * .8), .09), roll), (.05, tail(slow(one(AKFAR, i), k * .7), .2), roll * .5)]
    if second: parts.append((second, slow(one(GUN, i + 1), k * 1.25), .5))
    return at(d, *parts)
def cannon(v): return fade(press(clear(air(press(blast(v, (2.3, 2.6, 2.1)[v], 2.9, 1.3, .55), 2.4), .5), .6, .5), 2.), 1.1)
def artillery(): return fade(press(clear(air(press(blast(3, 3.3, 3.7, 1.7, .35, 0, .8), 2.4), .6), .6, .5), 1.9), 1.5)
def rumble(d, f0, dec): return gas(d, f0, dec, rough=.8) * np.minimum(1, T(d) / .05)
def explosion_small(v):
    k = (3., 3.5, 2.7)[v]; return fade(press(air(press(at(2.7, (0, blast(v, k, 2.7, 1.5, .3), 1.), (.03, rumble(2.4, 210, 1.3), .32), (.1, dirt(2.4, 240), .13)), 2.6), .7), 1.4), 1.)
def explosion_large(v):
    k = (4.6, 5.4)[v]; return fade(press(air(press(at(4.6, (0, blast(v + 1, k, 4.6, 2.1, .3, .16 + .05 * v, .9), 1.), (.05, rumble(4.2, 120, 2.8), .5), (.25, dirt(4., 700, .3), .15)), 2.8), .9), 2.2), 1.9)
def superweapon():
    fall = sweep(.7, lambda s: 900 - 700 * s, .9) * (T(.7) / .7) ** 2.5
    return fade(press(air(press(at(7., (0, fall, .25), (.7, blast(2, 7.5, 6.3, 2.8, .25, .35, 1.), 1.), (.8, rumble(6., 80, 5.5), .8), (1., dirt(5.6, 700, .6), .05)), 2.8), .25), 1.4), 2.8)
def rocket():
    d = 3.; t = T(d); far = 1 / (1 + (np.maximum(0, t - .15) / .6) ** 2); q = norm(filt(noise(d), 200, 3800)); tear = filt(np.maximum(0, q) ** 3, 120, 9000)
    roar = (sweep(d, lambda s: 240 + 1700 / (1 + (s / .5) ** 1.6), .7) + 1.3 * norm(tear) + .8 * norm(filt(noise(d), 45, 240))) * np.minimum(1, t / .03) * far * np.maximum(.25, 1 + .45 * norm(filt(noise(d), None, 16, 1)))
    return fade(press(at(d, (0, slow(one(GUN, 1), 1.7), .55), (.015, norm(roar), .9), (.3, tail(slow(one(GUNFAR, 1), 2.), .3), .4)), 1.6), 1.1)
def collapse():
    d = 4.2; r = np.random.default_rng(4); swell = np.minimum(1, T(d) / .25) * np.exp(-np.maximum(0, T(d) - 1.) * 1.3)
    parts = [(q, slow(one(GUN, i), k), g) for i, (q, k, g) in enumerate(((0, 4., .7), (.34, 5., .8), (.7, 4.4, .9), (1.1, 5.6, .7), (1.7, 3.8, .35)))]
    parts += [(.1 + 2.6 * r.random() ** 1.3, cut(slow(D('taiko' if i % 3 else 'anvil').play(1).mean(1), r.uniform(1.2, 2.4)), .5, .4) * 3, .12 * r.random()) for i in range(26)]
    return fade(press(at(d, *parts, (0, rumble(d, 260, 5.) * swell, .8), (0, dirt(d, 1700, .05), .45)), 1.8), 1.3)


ONE = {**{f'rifle-{i+1}': lambda i=i: rifle(i) for i in range(3)}, **{f'hmg-{i+1}': lambda i=i: hmg(i) for i in range(2)}, **{f'cannon-{i+1}': lambda i=i: cannon(i) for i in range(3)},
       **{f'explosion-small-{i+1}': lambda i=i: explosion_small(i) for i in range(3)}, **{f'explosion-large-{i+1}': lambda i=i: explosion_large(i) for i in range(2)}, **{f.__name__: f for f in (artillery, aa, superweapon, rocket, collapse)}}
