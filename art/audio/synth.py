"""Small synthesis toolkit. Everything is computed; no samples are used."""
import re
from functools import lru_cache
import numpy as np
from scipy import signal

SR = 44100
rng = np.random.default_rng(7)


def T(d): return np.arange(int(d * SR)) / SR
def noise(d): return rng.standard_normal(int(d * SR))
def norm(x): return x / (np.abs(x).max() + 1e-9)


def filt(x, lo=None, hi=None, order=2):
    if lo: x = signal.sosfilt(signal.butter(order, lo, 'high', fs=SR, output='sos'), x)
    if hi: x = signal.sosfilt(signal.butter(order, hi, 'low', fs=SR, output='sos'), x)
    return x


def freq(n):
    """'F#4', 'Bb3', 'Ek4' (koron: a quarter tone flat) -> Hz"""
    m = re.fullmatch(r'([A-G])([#bk]?)(\d)', n)
    semi = {'C': 0, 'D': 2, 'E': 4, 'F': 5, 'G': 7, 'A': 9, 'B': 11}[m[1]] + {'': 0, '#': 1, 'b': -1, 'k': -.5}[m[2]]
    return 440 * 2 ** ((semi - 9) / 12 + int(m[3]) - 4)


def tune(s):
    """'A4/2 -/1' -> [(start, Hz or None, beats)] and the total number of beats"""
    out, at = [], 0
    for tok in s.replace('|', ' ').split():
        n, d = tok.split('/')
        out.append((at, None if n == '-' else freq(n), float(d)))
        at += float(d)
    return out, at


class Loop:
    """A circular buffer: tails that pass the end land at the start, so the loop has no seam."""
    def __init__(self, seconds): self.x = np.zeros(int(seconds * SR))

    def add(self, t, s, g=1.):
        n, i = len(self.x), int(t * SR) % len(self.x)
        while len(s):
            k = min(n - i, len(s))
            self.x[i:i + k] += g * s[:k]
            s, i = s[k:], 0

    def reverb(self, seconds=2.2, wet=.25, hi=5000):
        self.x = self.x + wet * circ(self.x, ir(seconds, hi))
        return self


def ir(seconds, hi=5000):
    x = filt(np.random.default_rng(3).standard_normal(int(seconds * SR)), 180, hi) * np.exp(-6.9 * T(seconds) / seconds)
    return x / np.sqrt((x ** 2).sum())


def circ(x, h):
    h = np.pad(h, (0, max(0, len(x) - len(h))))[:len(x)]
    return np.fft.irfft(np.fft.rfft(x) * np.fft.rfft(h), len(x))


def circ_eq(x, lo=0, hi=20000, order=2):
    f = np.fft.rfftfreq(len(x), 1 / SR) + 1e-6
    return np.fft.irfft(np.fft.rfft(x) / np.sqrt((1 + (lo / f) ** (2 * order)) * (1 + (f / hi) ** (2 * order))), len(x))


def space(x, seconds=1., wet=.3, hi=4000):
    """Reverb for one-shots, with the tail kept"""
    h = ir(seconds, hi)
    return np.pad(x, (0, len(h) - 1)) + wet * signal.fftconvolve(x, h)


# ---------- instruments: f in Hz, d in seconds ----------
@lru_cache(None)
def pluck(f, d, pos=.13, bright=1., damp=1., strings=(0.,), knock=.0, bend=0., inh=8e-5):
    """Modal string: pluck position, damping that rises with frequency, several detuned strings"""
    ring = min(5., d + 1.2 / damp)
    t = T(ring)
    x = np.zeros_like(t)
    warp = t + (2 ** (bend / 12) - 1) * .07 * (1 - np.exp(-t / .07)) if bend else t
    for c in strings:
        f0 = f * 2 ** (c / 1200)
        for n in range(1, int(min(36, 11000 / f)) + 1):
            a = np.sin(np.pi * n * pos) / n ** (1.7 - .7 * bright)
            fn = f0 * n * np.sqrt(1 + inh * n * n)
            x += a * np.exp(-t * damp * (.9 + .22 * n + (fn / 3800) ** 2)) * np.sin(2 * np.pi * fn * warp + n * c)
    x /= len(strings)
    if knock: x[:len(T(.03))] += knock * filt(noise(.03), 900, 5000) * np.exp(-T(.03) * 200)
    x *= np.minimum(1, t / .0012) * np.minimum(1, (ring - t) / .15)
    return x


def sustain(f, d, amps, a=.08, r=.2, vib=4.8, depth=.004, breath=0., slide=0., detune=(0.,), dark=.4):
    """Additive wind, reed or bow. Upper partials follow the loudness envelope."""
    n = d + r
    t = T(n)
    env = np.minimum(1, t / a) * np.minimum(1, np.maximum(0, (n - t) / r))
    env = np.sin(env * np.pi / 2) * (.88 + .12 * np.sin(np.pi * np.minimum(1, t / d)))
    wob = depth * np.sin(2 * np.pi * vib * t) * np.clip((t - .25) / .4, 0, 1) + (2 ** (slide / 12) - 1) * np.exp(-t / .05)
    x = np.zeros_like(t)
    for c in detune:
        ph = 2 * np.pi * np.cumsum(f * 2 ** (c / 1200) * (1 + wob)) / SR
        for k, m in enumerate(amps, 1):
            if m and k * f < 12000: x += m * env ** (1 + dark * (k - 1) / 2) * np.sin(k * ph + k * c)
    x /= len(detune) * np.sum(np.abs(amps))
    if breath: x += breath * filt(noise(n)[:len(t)], f * 1.4, min(9000, f * 5)) * env
    return x


def saw(n, tilt=1.): return [1 / k ** tilt for k in range(1, n + 1)]
def formant(f, peaks, n=24): return [sum(g * np.exp(-((k * f - p) / w) ** 2) for p, w, g in peaks) + .02 / k for k in range(1, n + 1)]
def ney(f, d): return sustain(f, d, [1, .55, .42, .16, .1, .04], .11, .25, 5, .006, .10, -.6)
def flute(f, d): return sustain(f, d, [1, .5, .14, .12, .05], .06, .2, 5.4, .006, .05, .4)
def pipe(f, d): return sustain(f, d, [1, .16, .3, .06, .08], .04, .15, 5.8, .007, .035, -.3)
def clarinet(f, d): return sustain(f, d, [1, .05, .6, .05, .35, .05, .16, .04, .08], .07, .18, 4.6, .003, .015, -.8)
def horn(f, d): return sustain(f, d, saw(12, 1.15), .16, .35, 4.4, .002, .004, 0, (-4, 5), 1.3)
def bayan(f, d): return sustain(f, d, [1, .7, .55, .5, .3, .3, .2, .16, .12, .1, .07, .05], .07, .12, 5.2, .001, .004, 0, (-6, 7), .3)
def bow(f, d): return sustain(f, d, formant(f, [(280, 200, 1), (520, 300, .8), (1300, 700, .3), (2500, 900, .12)]), .14, .3, 5.3, .005, .006, -.2, (-3, 4))
def choir(f, d): return sustain(f, d, formant(f, [(420, 170, 1), (800, 190, .5), (2500, 500, .08)]), .5, .8, 4.3, .004, .012, 0, (-14, -5, 6, 13))
def pad(f, d): return sustain(f, d, saw(int(min(9, 2200 / f + 1)), 1.6), .7, 1., .3, .001, 0, 0, (-8, 0, 7))
def epiano(f, d): return norm(np.exp(-T(d + 1) * 1.5) * np.sin(2 * np.pi * f * T(d + 1) + 1.1 * np.exp(-T(d + 1) * 4) * np.sin(2 * np.pi * f * T(d + 1)))) * np.minimum(1, (d + 1 - T(d + 1)) / .3)


def bell(f, d, ratios=(.5, 1, 1.19, 1.5, 2, 2.74, 3.76), decay=1.):
    t = T(d)
    return sum(np.sin(2 * np.pi * f * r * t + i) * np.exp(-t * decay * (.5 + .5 * i)) / (1 + .5 * i) for i, r in enumerate(ratios)) / 3 * np.minimum(1, t / .004) * np.minimum(1, (d - t) / .2)


def drum(f, d=.6, drop=.5, dec=8, slap=.2, tone=1500):
    """Membrane with its first inharmonic modes, a short pitch drop and finger noise"""
    t = T(d)
    ph = 2 * np.pi * np.cumsum(f * (1 + drop * np.exp(-t * 35))) / SR
    x = sum(g * np.sin(r * ph) * np.exp(-t * dec * k) for r, g, k in [(1, 1, 1), (1.59, .45, 1.8), (2.14, .3, 2.4), (2.65, .18, 3.2)])
    return x * np.minimum(1, t / .002) + slap * filt(noise(d), tone * .6, tone * 2.5) * np.exp(-t * 70)


def shaker(d=.12, lo=4000, hi=9500, dec=45): return filt(noise(d), lo, hi) * np.exp(-T(d) * dec) * np.minimum(1, T(d) / .008) * .5
def jingle(d=.25): return sum(np.sin(2 * np.pi * f * T(d) + f) for f in (3910, 4730, 5570, 6890, 8130)) * np.exp(-T(d) * 22) * .1 + shaker(d, 5000, 10000, 25) * .5
