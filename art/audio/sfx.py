"""Effects from noise, pressure waves and filters. Low hits carry 150-500 Hz grit so a phone speaker can show them."""
import numpy as np
from synth import *


def at(n, *parts):
    """Mix [(seconds, signal, gain)] into n seconds"""
    x = np.zeros(int(n * SR))
    for t, s, g in parts:
        i = int(t * SR); s = s[:len(x) - i]; x[i:i + len(s)] += g * s
    return x


def fade(x, s=.05): n = int(s * SR); x = x.copy(); x[-n:] *= np.linspace(1, 0, n) ** 2; return x
def exp(d, k): return np.exp(-T(d) * k)
def crack(ms=1.2, hi=11000): # pressure N-wave
    n = int(ms * SR / 1000); return filt(np.pad(np.linspace(1, -1, n), (0, 400)), None, hi)
def thump(d, f0, f1, k, dec): t = T(d); return np.sin(2 * np.pi * np.cumsum(f1 + (f0 - f1) * np.exp(-t * k)) / SR) * np.exp(-t * dec)
def boom(d, hi, dec, lo=30): return norm(filt(noise(d), lo, hi)) * exp(d, dec)
def sweep(d, f, q=2.):
    """Noise through a band that follows f(t) (STFT gain)"""
    F, t, Z = signal.stft(noise(d), SR, nperseg=2048)
    c = f(np.clip(t, 0, d))[None, :]
    _, y = signal.istft(Z * np.exp(-(q * np.log2((F[:, None] + 1) / c)) ** 2), SR, nperseg=2048)
    return norm(np.pad(y, (0, SR))[:int(d * SR)])
def grit(x, g=.8):
    """Harmonics at 150-900 Hz derived from the low hit, so it survives a phone speaker"""
    return filt(x, 45) + g * filt(np.tanh(5 * x), 170, 900)
def debris(d, n, lo=500, hi=4500, start=0.):
    x = np.zeros(int(d * SR))
    for _ in range(n):
        t = start + (d - start - .1) * rng.random() ** 1.8; k = 20 + rng.random() * 60; f = lo * (hi / lo) ** rng.random()
        s = filt(noise(.12), f * .7, min(f * 1.5, 15000)) * exp(.12, k); i = int(t * SR); x[i:i + len(s)] += s[:len(x) - i] * rng.random() * (1 - .6 * t / d)
    return norm(x)


# ---------- real blasts: a pressure wave, turbulent gas whose high end dies first, and the echo of open land ----------
def wave(ms, k=1.):
    """Friedlander pressure wave of a blast"""
    t = T(ms * 6 / 1000) / (ms / 1000); return (1 - t) * np.exp(-k * t)
def gas(d, f0, dec, tilt=1.1, low=1.5, rough=0.):
    """Noise around f0 Hz in half octaves. dec: seconds until -60 dB at f0; higher bands fade faster, lower ones slower"""
    t = T(d); out = np.zeros_like(t); f = 28.
    while f < 14000:
        g = 1 / ((1 + (f0 / f) ** low) * (1 + (f / f0) ** tilt)); t60 = dec * (f0 / f) ** (.55 if f > f0 else .3)
        n = signal.sosfilt(signal.butter(2, (f / 1.2, min(f * 1.2, 20000)), 'band', fs=SR, output='sos'), noise(d)); n /= n.std() + 1e-9
        out += g * n * np.exp(-6.9 * t / t60); f *= 2 ** .5
    if rough: out *= np.maximum(.1, 1 + rough * norm(filt(noise(d), None, 26, 1)) * np.minimum(1, t / .05))
    return norm(out)
def air(x, k=1.): return norm(filt(x, 40) + 1.4 * k * filt(x, 320) + 1.8 * k * filt(x, 1700))  # small speakers live above 300 Hz
_land = {}
def outdoors(x, d=1.8, wet=.4, near=.12):
    """Echoes from ground, walls and hills, each later one duller, over a soft rolling tail"""
    if d not in _land:
        r = np.random.default_rng(int(d * 100)); h = np.zeros(int(d * SR))
        for q in np.sort(near + (d - near - .1) * r.random(22) ** 1.7):
            m = int((.02 + .09 * r.random()) * SR); s = filt(r.standard_normal(m) * np.hanning(m), 60, 350 + 3200 * np.exp(-2.6 * q)); k = int(q * SR)
            s = s[:len(h) - k]; h[k:k + len(s)] += s / (np.sqrt((s ** 2).sum()) + 1e-9) * np.exp(-3.6 * q / d) * (.4 + r.random())
        u = T(d)[:len(h)]; tail = filt(r.standard_normal(len(h)), 45, 900) * np.minimum(1, u / .08) * np.exp(-5.5 * u / d); h += .8 * tail / np.sqrt((tail ** 2).sum())
        _land[d] = h / np.sqrt((h ** 2).sum())
    k = int(.0065 * SR); y = np.pad(x, (0, len(_land[d]) - 1)); y[k:] -= .35 * filt(y, None, 2600)[:-k]
    return y + wet * signal.fftconvolve(x, _land[d])
def shot(f0, dec, ms, body=1., d=.6, rough=0.):
    """One firearm or gun: shock crack, muzzle blast, gas"""
    x = at(d, (0, crack(.35, 16000), .8), (.0007, wave(ms), 1.1), (.0007, gas(d - .01, f0, dec, rough=rough) * np.minimum(1, T(d - .01) / .0006), body), (.0007, filt(noise(.02), 2500, 15000) * exp(.02, 260), .28))
    return np.tanh(1.5 * x)


def rifle(v):
    f = [1, 1.12, .9][v]
    bolt = at(.12, (0, filt(noise(.012), 2200, 7500) * exp(.012, 380), 1.), (.041, filt(noise(.014), 1700, 6000) * exp(.014, 300), .7))
    return fade(air(outdoors(at(.6, (0, shot(820 * f, .15, .55), 1.), (.05, bolt, .035)), 1.2, .32), 0.5)[:int(1.4 * SR)], .5)


def hmg(v):
    parts, t = [], 0.
    for i in range(5): parts.append((t, shot((430, 380)[v] * (1 + .05 * rng.standard_normal()), .2, 1., d=.4), .85 + .15 * rng.random())); t += (.105, .12)[v] + .004 * rng.standard_normal()
    return fade(air(outdoors(at(t + .3, *parts), 1.5, .3), 0.5)[:int(2. * SR)], .7)


def cannon(v):
    f = [1, .88, 1.12][v]
    x = at(1.8, (0, shot(125 * f, .75, 5., 1.25, 1.7), 1.), (0, gas(.5, 900 * f, .22), .45), (.03, gas(1.6, 260 * f, 1., rough=.5), .3))
    return fade(air(outdoors(np.tanh(1.3 * x), 2.4, .42), 1.0)[:int(2.9 * SR)], 1.1)


def artillery():
    x = at(2.4, (0, shot(85, 1.1, 8., 1.4, 2.3), 1.), (0, gas(.6, 700, .3), .35), (.04, gas(2.2, 170, 1.6, rough=.6), .4))
    return fade(air(outdoors(np.tanh(1.4 * x), 3., .5), 1.1)[:int(3.7 * SR)], 1.5)


def rocket():
    d = 2.6; t = T(d); q = noise(d); far = 1 / (1 + (np.maximum(0, t - .12) / .5) ** 2)
    # exhaust: broad roar that turns duller as it flies off, torn up by sharp crackle
    roar = sweep(d, lambda s: 260 + 1500 / (1 + (s / .45) ** 1.6), .75); tear = np.maximum(0, norm(filt(q, 250, 3500))) ** 3; tear = filt(tear, 120, 9000)
    low = norm(filt(noise(d), 45, 260)); x = (roar + 1.5 * norm(tear) + .7 * low) * np.minimum(1, t / .025) * far * np.maximum(.2, 1 + .5 * norm(filt(noise(d), None, 18, 1)))
    return fade(outdoors(np.tanh(1.2 * at(d, (0, shot(210, .35, 3., .9, .9), .8), (.01, norm(x), .95))), 1.8, .3)[:int(3. * SR)], 1.)


def aa():
    parts = [(i * .085 + .004 * rng.standard_normal() + .01, shot(330 * (1 + .04 * rng.standard_normal()), .24, 1.4, d=.45), .8 + .2 * rng.random()) for i in range(7)]
    parts += [(.8 + .17 * i, filt(shot(140, .5, 5., d=.7), None, 900), .16) for i in range(3)]  # flak bursts far away
    return fade(air(outdoors(at(1.9, *parts), 1.8, .32), 0.4)[:int(2.6 * SR)], .8)


def jet():
    d = 3.4; t = T(d); u = (t - 1.45) / .42
    lev = 1 / (1 + u ** 2) ** np.where(u < 0, .95, .62); dop = 1 - .34 * (np.arctan(u * 1.6) / np.pi + .5)
    roar = sweep(d, lambda s: 350 + 2600 / (1 + ((s - 1.45) / .4) ** 2)) + .8 * norm(filt(noise(d), 60, 500))
    ph = 2 * np.pi * np.cumsum(2900 * dop) / SR
    x = (roar + .035 * np.sin(ph) + .02 * np.sin(1.52 * ph)) * lev
    return fade(np.tanh(1.3 * x) * np.minimum(1, t / .25), .7)


def drone():
    d = 2; t = T(d); x = 0  # whole cycles in 2 s, so it loops
    for i, f in enumerate((148, 151.5, 156, 160.5)):
        ph = 2 * np.pi * f * t + .35 * np.sin(2 * np.pi * (1 + i % 3) * t + i)
        x = x + sum(np.sin(k * ph + i * k) / k ** .8 for k in (1, 2, 3, 4, 6, 8, 10, 14))
    hiss = circ_eq(noise(d), 1500, 6000) * (1 + .4 * np.sin(2 * np.pi * 148 * t))
    return circ_eq(np.tanh(.35 * x) + .12 * hiss, 130, 5000)


def engine():
    d = 3; t = T(d); base = 24  # firing order pulses, uneven cylinders, tread clatter; all periodic in 3 s
    amp = [1, .72, .9, .66, .95, .78]; x = np.zeros_like(t)
    body = at(.09, (0, thump(.09, 140, 62, 30, 34), 1.), (0, filt(noise(.09), 90, 900) * exp(.09, 45), .5))
    L = Loop(d); L.x = x
    for i in range(d * base): L.add(i / base + .0012 * np.sin(i * 1.7), body, amp[i % 6])
    for i in range(d * 7): L.add(i / 7 + .012 * np.sin(i * 2.3), filt(noise(.06), 900, 3600) * exp(.06, 70) , .16 + .05 * (i % 3))
    whine = np.sin(2 * np.pi * 412 * t + 1.5 * np.sin(2 * np.pi * t / 3 * 2)) * .035
    return circ_eq(.6 * np.tanh(1.3 * L.x) + .9 * circ_eq(np.tanh(4 * L.x), 180, 900) + whine + .05 * circ_eq(noise(d), 100, 700), 60, 4200)


def dirt(d, n, start=.2):
    """Earth and splinters raining back down"""
    x = np.zeros(int(d * SR))
    for _ in range(n):
        q = start + (d - start - .1) * rng.beta(1.6, 3.2); f = 300 * 14 ** rng.random(); m = .006 + .03 * rng.random(); s = filt(noise(m), f * .6, min(f * 2.2, 14000)) * np.hanning(int(m * SR)); i = int(q * SR)
        x[i:i + len(s)] += s[:len(x) - i] * rng.random() ** 2.5
    return norm(x)
def explosion_small(v):
    f = [1, .85, 1.18][v]
    x = at(2., (0, shot(110 * f, .8, 4., 1.2, 1.6), 1.), (0, gas(.5, 1100 * f, .25), .4), (.02, gas(1.9, 230 * f, 1.3, rough=.8), .5), (0, dirt(1.9, 260), .16))
    return fade(air(outdoors(np.tanh(1.4 * x), 2.1, .4), 1.0)[:int(2.7 * SR)], 1.)


def explosion_large(v):
    f = [1, .87][v]
    x = at(3.6, (0, shot(62 * f, 1.7, 11., 1.4, 3.4), 1.), (0, gas(.8, 800 * f, .4), .4), (.05, gas(3.4, 140 * f, 2.8, rough=.9), .75), (.19, shot(80 * f, 1.2, 8., 1., 2.5), .45), (0, dirt(3.5, 700, .35), .2))
    return fade(air(outdoors(np.tanh(1.5 * x), 3.4, .45), 1.5)[:int(4.6 * SR)], 1.8)


def build():
    x = at(1.4, (0, thump(.4, 150, 62, 30, 11), 1.1), (0, boom(.35, 600, 16, 80), .7), (.03, bell(310, .6, (1, 1.51, 2.37, 3.3), 16), .12), (.03, debris(.5, 12, 1200, 5000), .15),
           (.36, thump(.3, 190, 95, 40, 16), .6), (.36, bell(465, .7, (1, 1.51, 2.37, 3.3), 14), .12), (.36, filt(noise(.08), 1500, 6000) * exp(.08, 60), .3),
           (.42, sweep(.7, lambda t: 3500 - 1500 * t) * exp(.7, 5) * np.minimum(1, T(.7) / .05), .16))
    return fade(space(grit(np.tanh(1.4 * x), .5), .7, .15, 3000)[:int(1.7 * SR)], .4)


def collapse():
    d = 3.6; swell = np.minimum(1, T(d) / .2) * np.exp(-np.maximum(0, T(d) - .9) * 1.5)
    parts = [(0, norm(filt(noise(d), 40, 420)) * swell * np.maximum(.1, 1 + .8 * norm(filt(noise(d), None, 14, 1))), .8), (0, norm(filt(noise(d), 300, 2600)) * swell, .22), (0, dirt(d, 1500, .05), .5)]
    parts += [(q, shot(f, .5, 5., 1., .9), g) for q, f, g in ((.03, 110, .6), (.31, 85, .8), (.62, 95, .9), (.98, 70, .7), (1.45, 120, .4), (1.9, 90, .25))]
    return fade(outdoors(np.tanh(1.3 * at(d, *parts)), 2., .3)[:int(4.2 * SR)], 1.2)


def alarm():
    d = 3.6; t = T(d); u = (t % 1.2) / 1.2; f = 392 + 262 * np.sin(np.pi * np.minimum(1, u * 1.08)) ** .8
    ph = 2 * np.pi * np.cumsum(f) / SR
    x = sum(np.sin(k * ph) / k for k in (1, 2, 3, 5, 7)) + .5 * sum(np.sin(k * ph * 1.006) / k for k in (1, 3, 5))
    x = filt(np.tanh(x), 280, 3800) * np.minimum(1, t / .05) * (.55 + .45 * np.minimum(1, np.minimum(u, 1 - u) / .06))
    return fade(space(x, 1.3, .3, 2800)[:int(4.1 * SR)], .7)


def superweapon():
    d = 6.; fall = sweep(.7, lambda s: 900 - 700 * s, .9) * (T(.7) / .7) ** 2.5
    x = at(d, (0, fall, .35), (.7, shot(40, 3., 25., 1.5, 5.2), 1.), (.7, gas(1.2, 700, .7), .45), (.8, gas(5.1, 90, 5.5, rough=.9), .9), (1.05, shot(55, 2.2, 14., 1.2, 4.), .5), (.75, dirt(5.1, 1600, .6), .2))
    return fade(air(outdoors(np.tanh(1.6 * x), 4.4, .5), 1.6)[:int(7. * SR)], 2.6)


def tone(f, d, k, h=(1, .3, .12)): return sum(a * np.sin(2 * np.pi * f * (i + 1) * T(d)) for i, a in enumerate(h)) * exp(d, k) * np.minimum(1, T(d) / .002)
def tap(): return fade(at(.09, (0, tone(1500, .08, 75), .7), (0, tone(620, .08, 60), .6), (0, filt(noise(.01), 3000, 9000) * exp(.01, 500), .3)), .02)
def ready(): return fade(space(at(.7, (0, tone(587.3, .6, 7), .7), (.12, tone(880, .55, 6), .8), (.12, tone(1174.7, .55, 9), .25)), .6, .15), .25)
def tick(): return fade(at(.16, (0, tone(980, .15, 34, (1, .2, .3)), .9), (0, filt(noise(.012), 2500, 8000) * exp(.012, 350), .35)), .03)
def start():
    x = at(2.2, (0, thump(1.4, 170, 52, 18, 3.6), 1.1), (0, boom(1.2, 600, 6), .6), (0, filt(noise(1.4), 3000, 10000) * exp(1.4, 4), .16),
           *[(.0, horn(f, 1.5) * np.minimum(1, exp(1.85, .9)), .6) for f in (146.8, 220, 293.7, 440)])
    return fade(space(grit(np.tanh(1.4 * x), .5), 1.3, .22, 3500)[:int(2.8 * SR)], .8)
def error(): return fade(at(.42, *[(t, np.tanh(2.5 * sum(np.sin(2 * np.pi * f * T(.14)) for f in (208, 311))) * np.minimum(1, np.minimum(T(.14) / .005, (.14 - T(.14)) / .03)), .6) for t in (0, .19)]), .04)
def cash():
    parts = []
    for i, f in enumerate((2093, 2637, 3136)):
        parts += [(i * .065, bell(f, .4, (1, 1.52, 2.4), 13), .7), (i * .065, tone(f / 4, .2, 26), .25), (i * .065, filt(noise(.015), 4000, 11000) * exp(.015, 300), .25)]
    return fade(at(.55, *parts), .1)


ONE = {**{f'rifle-{i+1}': (lambda i=i: rifle(i)) for i in range(3)}, **{f'hmg-{i+1}': (lambda i=i: hmg(i)) for i in range(2)},
       **{f'cannon-{i+1}': (lambda i=i: cannon(i)) for i in range(3)}, **{f'explosion-small-{i+1}': (lambda i=i: explosion_small(i)) for i in range(3)},
       **{f'explosion-large-{i+1}': (lambda i=i: explosion_large(i)) for i in range(2)},
       **{f.__name__: f for f in (artillery, rocket, aa, jet, build, collapse, alarm, superweapon, tap, ready, tick, start, error, cash)}}
LOOPS = dict(drone=drone, engine=engine)
