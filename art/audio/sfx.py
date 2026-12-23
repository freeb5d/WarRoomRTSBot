"""Effects from noise, tuned decays and filters. Low hits carry 150-500 Hz grit so a phone speaker can show them."""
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


def rifle(v):
    f = [1, 1.13, .89][v]
    x = at(.55, (0, crack(.9 / f), 1.1), (0, filt(noise(.05), 2200 * f, 12000) * exp(.05, 95), .75),
           (0, filt(noise(.14), 700 * f, 2600 * f) * exp(.14, 42), .9), (0, thump(.12, 420 * f, 160, 60, 38), .5),
           (.028, filt(noise(.03), 1800, 9000) * exp(.03, 160), .12), (.02, filt(noise(.5), 350, 1900) * exp(.5, 13), .16))
    return fade(np.tanh(1.8 * x))


def _heavy(f=1.):
    return np.tanh(2. * at(.3, (0, crack(1.6), 1.5), (0, filt(noise(.2), 350 * f, 2100 * f) * exp(.2, 34), 1.7),
                           (0, thump(.25, 260 * f, 85, 45, 24), .65), (.035, filt(noise(.04), 2500, 7000) * exp(.04, 120), .1)))
def hmg(v):
    parts, t = [], 0.
    for i in range(5): parts.append((t, _heavy(1 + .05 * rng.standard_normal() - .06 * v), .85 + .15 * rng.random())); t += (.108, .122)[v] + .004 * rng.standard_normal()
    return fade(space(at(t + .25, *parts), .5, .16, 3000), .2)


def cannon(v):
    f = [1, .88, 1.12][v]
    x = at(1.7, (0, crack(2.4), .9), (0, filt(noise(.09), 900, 7000) * exp(.09, 50), .6), (0, thump(1.4, 210 * f, 46 * f, 22, 4.6), 1.35),
           (0, boom(1.2, 420 * f, 7), 1.), (.01, boom(1.6, 900, 5., 120), .35))
    return fade(space(grit(np.tanh(2.3 * x)), 1.1, .16, 1800)[:int(2. * SR)], .5)


def artillery():
    x = at(2.6, (0, thump(1.2, 170, 40, 16, 4), 1.4), (0, boom(1.6, 300, 4.5), 1.), (0, crack(3, 5000), .5),
           (.08, sweep(2., lambda t: 1500 * np.exp(-t * 1.1) + 260) * np.minimum(1, T(2.) / .15) * exp(2., 2.2), .22))
    return fade(space(grit(np.tanh(2. * x)), 1.4, .2, 1500)[:int(2.8 * SR)], .7)


def rocket():
    t = T(2.2); crackle = np.abs(filt(noise(2.2), None, 45)); crackle = .5 + .9 * norm(crackle)
    x = sweep(2.2, lambda t: 500 + 2300 * np.exp(-((t - .25) / .35) ** 2) + 300 * np.exp(-t)) * np.minimum(1, t / .07) * np.exp(-np.maximum(0, t - .25) * 1.9) * crackle
    return fade(np.tanh(1.7 * at(2.2, (0, thump(.4, 240, 70, 25, 9), .8), (0, filt(noise(.15), 400, 5000) * exp(.15, 28), .7), (0, x, 1.1), (0, boom(2.2, 260, 1.7), .5))), .6)


def aa():
    parts = []
    for i in range(7):
        t = i * .083
        parts += [(t, _heavy(1.35), .8), (t + .01, bell(1240, .2, (1, 1.47, 2.09), 30), .12)]
    parts += [(.75 + .13 * i, boom(.4, 700, 14, 90), .22) for i in range(3)]  # flak bursts far away
    return fade(space(at(1.5, *parts), .7, .18, 2600), .4)


def jet():
    d = 3.4; t = T(d); u = (t - 1.45) / .42
    lev = 1 / (1 + u ** 2) ** np.where(u < 0, .95, .62); dop = 1 - .34 * (np.arctan(u * 1.6) / np.pi + .5)
    roar = sweep(d, lambda s: 350 + 2600 / (1 + ((s - 1.45) / .4) ** 2)) + .8 * norm(filt(noise(d), 60, 500))
    ph = 2 * np.pi * np.cumsum(2900 * dop) / SR
    x = (roar + .13 * np.sin(ph) + .08 * np.sin(1.52 * ph) + .05 * np.sin(.5 * ph)) * lev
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


def explosion_small(v):
    f = [1, .85, 1.18][v]
    x = at(1.3, (0, crack(2), .7), (0, thump(.8, 190 * f, 50 * f, 20, 7), 1.1), (0, boom(1.1, 1100 * f, 7.5, 60), 1.2),
           (0, filt(noise(.12), 1500, 8000) * exp(.12, 30), .4), (0, debris(1.2, 26, start=.12), .16))
    return fade(space(grit(np.tanh(2. * x), .6), .8, .15, 2200)[:int(1.6 * SR)], .45)


def explosion_large(v):
    f = [1, .87][v]
    x = at(3.2, (0, crack(4, 6000), .7), (0, thump(2.4, 150 * f, 34 * f, 11, 2.3), 1.3), (0, boom(2.8, 700 * f, 2.7, 35), 1.2), (.09, boom(2., 380, 3.4), .7),
           (0, filt(noise(.3), 1200, 7000) * exp(.3, 14), .4), (0, debris(3., 80, start=.25), .2))
    return fade(space(grit(np.tanh(2.2 * x)), 2., .2, 1600)[:int(3.8 * SR)], 1.)


def build():
    x = at(1.4, (0, thump(.4, 150, 62, 30, 11), 1.1), (0, boom(.35, 600, 16, 80), .7), (.03, bell(310, .6, (1, 1.51, 2.37, 3.3), 7), .3), (.03, debris(.5, 12, 1200, 5000), .15),
           (.36, thump(.3, 190, 95, 40, 16), .6), (.36, bell(465, .7, (1, 1.51, 2.37, 3.3), 6), .28), (.36, filt(noise(.08), 1500, 6000) * exp(.08, 60), .3),
           (.42, sweep(.7, lambda t: 3500 - 1500 * t) * exp(.7, 5) * np.minimum(1, T(.7) / .05), .16))
    return fade(space(grit(np.tanh(1.4 * x), .5), .7, .15, 3000)[:int(1.7 * SR)], .4)


def collapse():
    d = 3.; swell = np.minimum(1, T(d) / .25) * np.exp(-np.maximum(0, T(d) - .7) * 1.5)
    parts = [(0, boom(d, 320, 0) * swell, 1.1), (0, norm(filt(noise(d), 200, 1500)) * swell, .5), (0, debris(d, 170, 250, 4000), .55), (0, bell(170, 1.6, (1, 1.43, 2.2, 3.1), 3), .25)]
    parts += [(t, thump(.6, 130, 48, 25, 8), g) for t, g in ((.05, .7), (.38, .9), (.7, 1.), (1.15, .6), (1.6, .35))]
    return fade(space(np.tanh(1.7 * at(d, *parts)), 1.4, .18, 1800)[:int(3.6 * SR)], .9)


def alarm():
    d = 3.6; t = T(d); u = (t % 1.2) / 1.2; f = 392 + 262 * np.sin(np.pi * np.minimum(1, u * 1.08)) ** .8
    ph = 2 * np.pi * np.cumsum(f) / SR
    x = sum(np.sin(k * ph) / k for k in (1, 2, 3, 5, 7)) + .5 * sum(np.sin(k * ph * 1.006) / k for k in (1, 3, 5))
    x = filt(np.tanh(x), 280, 3800) * np.minimum(1, t / .05) * (.55 + .45 * np.minimum(1, np.minimum(u, 1 - u) / .06))
    return fade(space(x, 1.3, .3, 2800)[:int(4.1 * SR)], .7)


def superweapon():
    d = 5.2; rise = sweep(.55, lambda t: 400 * 2 ** (t * 6)) * (T(.55) / .55) ** 2.5
    x = at(d, (0, rise, .5), (.55, crack(6, 5000), 1.), (.55, thump(4., 130, 28, 7, 1.15), 1.4), (.55, boom(4.4, 520, 1.3, 30), 1.2), (.7, boom(3.6, 1500, 2.4, 150), .5),
           (.55, filt(noise(.6), 900, 8000) * exp(.6, 7), .5), (1., thump(3., 90, 38, 6, 1.6), .7), (.9, debris(4., 130, 300, 3500), .22))
    return fade(space(grit(np.tanh(2.3 * x)), 2.8, .22, 1300)[:int(6. * SR)], 2.)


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
