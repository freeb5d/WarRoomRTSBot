"""An orchestra of recorded instruments (VSCO 2 CE and VCSL, both CC0), a stereo stage that loops without a seam, and a concert hall."""
import time, re, os, urllib.request, urllib.parse
from concurrent.futures import ThreadPoolExecutor
from functools import lru_cache
from pathlib import Path
import numpy as np, soundfile as sf
from scipy import signal
from synth import SR, T, filt, freq, tune
BASE = dict(S='https://raw.githubusercontent.com/sgossner/VSCO-2-CE/master/', L='https://raw.githubusercontent.com/sgossner/VCSL/master/', F='https://raw.githubusercontent.com/buddingmonkey/FreeFirearmsSFXLibrary/master/')
STORE = Path(os.environ.get('SAMPLES', 'samples')); STORE.mkdir(exist_ok=True)
LIST = [l.split(' ', 1) for l in (Path(__file__).parent / 'samples.txt').read_text().splitlines()]
rng = np.random.default_rng(11); midi = lambda f: 69 + 12 * np.log2(f / 440)


def fetch(lib, path):
    p = STORE / re.sub(r'[^\w.#-]', '_', path)
    if not p.exists():
        for k in range(8):
            try: b = urllib.request.urlopen(BASE[lib] + urllib.parse.quote(path), timeout=90).read(); break
            except Exception:
                if k == 7: raise
                time.sleep(2 ** k + rng.random())  # the store limits how fast we may ask
        t = p.with_suffix('.part'); t.write_bytes(b); t.rename(p)
    return p


@lru_cache(None)
def sample(lib, path):
    """stereo, 44.1 kHz, silence before the attack removed, every recording equally loud"""
    x, sr = sf.read(fetch(lib, path), dtype='float64', always_2d=True); x = x[:, :2] if x.shape[1] > 1 else np.repeat(x, 2, 1)
    if sr != SR: g = np.gcd(sr, SR); x = signal.resample_poly(x, SR // g, sr // g)
    m = np.abs(x).max(1); i = max(0, int(np.argmax(m > m.max() * .02)) - int(.004 * SR)); x = x[i:]
    w = int(.2 * SR); e = np.convolve((x ** 2).mean(1), np.ones(w) / w)[::200]; return (x / np.sqrt(e.max() + 1e-12) * .12).astype(np.float32)


DYN = dict(ppp=1, pp=2, p=3, mp=4, mf=5, f=6, ff=7, fff=8); PC = dict(C=0, D=2, E=4, F=5, G=7, A=9, B=11)
class Inst:
    """Recorded notes of one instrument. held: may be sustained by a hidden loop"""
    def __init__(self, pattern, held=False, near=False):
        self.held, self.notes = held, []
        for lib, p in LIST:
            if not re.search(pattern, p): continue
            f = p.rsplit('/', 1)[1]; m = re.search(r'(?:^|_)([A-G])(#?)(\d)(?=_)', f)
            if not m: continue
            v = re.search(r'_vl?(\d+)(?=[_.])|_(p{1,3}|m[pf]|f{1,3})(?=[_\d.])', f)
            self.notes.append((PC[m[1]] + (m[2] == '#') + 12 * int(m[3]) + 12, (int(v[1]) if v[1] else DYN[v[2]]) if v else 1, lib, p))
        assert self.notes, pattern
        with ThreadPoolExecutor(12) as t: list(t.map(lambda n: fetch(*n[2:]), self.notes))
        self.turn = 0; self.cents = {}; self.shift = 0
        if self.notes[0][0]: # libraries disagree about which C is C4: listen to a few notes
            keys = sorted({n[0] for n in self.notes}); votes = [self._listen(k) for k in (keys[len(keys) // 4], keys[len(keys) // 2], keys[len(keys) * 3 // 4])]; self.shift = int(np.median(votes)); print('GAME', pattern, 'notes', len(self.notes), 'octave', votes, flush=True)
    def _corr(self, x, f):
        """how well the sound repeats at the period of f, and by how many cents it is off"""
        x = x[int(.12 * SR):int(.62 * SR)].mean(1); x = x - x.mean(); best = (0, 0)
        for c in range(-60, 61, 5):
            L = SR / (f * 2 ** (c / 1200)); i = int(L)
            if i + 2 >= len(x) // 2: continue
            a = x[:len(x) - i - 1]; b = x[i:len(x) - 1] * (1 - L + i) + x[i + 1:] * (L - i); n = min(len(a), len(b)); r = (a[:n] @ b[:n]) / np.sqrt((a[:n] @ a[:n]) * (b[:n] @ b[:n]) + 1e-12); best = max(best, (r, c))
        return best
    def _listen(self, key):
        x = sample(*next(n for n in self.notes if n[0] == key)[2:]); r = [(self._corr(x, 440 * 2 ** ((key + o - 69) / 12))[0], o) for o in (24, 12, 0, -12)]; top = max(r)[0]
        return next(o for c, o in r if c > .9 * top)
    def play(self, note, d, vel=.8, bend=None, release=None):
        """note: MIDI number, may be fractional. vel 0..1"""
        want = note - self.shift; k = min({n[0] for n in self.notes}, key=lambda q: abs(q - want)); layer = sorted({n[1] for n in self.notes if n[0] == k}); v = layer[min(len(layer) - 1, int(vel * len(layer)))]
        pick = [n for n in self.notes if n[0] == k and n[1] == v]; self.turn += 1; s = pick[self.turn % len(pick)]; x = sample(*s[2:])
        if s[3] not in self.cents: r, c = self._corr(x, 440 * 2 ** ((k + self.shift - 69) / 12)); self.cents[s[3]] = c if r > .75 else 0
        step = 2 ** ((want - k - self.cents[s[3]] / 100) / 12); rel = release if release is not None else .3 if self.held else .5; n = int((d + rel) * SR)
        at = step * (np.arange(n) if bend is None else np.cumsum(2 ** (np.interp(np.arange(n) / SR, *zip(*bend)) / 12)))
        if self.held: # go back and forth inside the steady part when the note is longer than the recording
            a, b = .35 * len(x), .8 * len(x); over = at > b; u = (at[over] - b) % (2 * (b - a)); at = at.copy(); at[over] = np.where(u < b - a, b - u, a + u - (b - a))
        i = np.minimum(at.astype(int), len(x) - 2); q = (at - i)[:, None]; y = x[i] * (1 - q) + x[i + 1] * q; y[at >= len(x) - 2] = 0
        r = int(rel * SR); y[-r:] *= (np.cos(np.linspace(0, np.pi, r)) * .5 + .5)[:, None]; return y * (.35 + .65 * vel)
class Hit:
    """Drums, cymbals and bells without a pitch: round robin through the recordings"""
    def __init__(self, pattern, pitch=0., cut=None):
        self.s = [n for n in LIST if re.search(pattern, n[1])]; assert self.s, pattern; self.p, self.cut, self.turn = pitch, cut, 0
        with ThreadPoolExecutor(12) as t: list(t.map(lambda n: fetch(*n), self.s))
    def play(self, vel=.8, pitch=0.):
        self.turn += 1; x = sample(*self.s[self.turn % len(self.s)]); at = np.arange(0, len(x) - 2, 2 ** ((self.p + pitch) / 12)); i = at.astype(int); q = (at - i)[:, None]; y = x[i] * (1 - q) + x[i + 1] * q
        if self.cut: n = int(self.cut * SR); y = y[:n]; y = y * np.linspace(1, 0, len(y))[:, None] ** 1.5
        return y * vel


class Stage:
    """Circular stereo buffers, one per seat. Tails that pass the end land at the start."""
    def __init__(self, seconds): self.n = int(seconds * SR); self.seat = {}
    def add(self, seat, t, y, g=1.):
        b = self.seat.setdefault(seat, np.zeros((self.n, 2))); i = int(round(t * SR)) % self.n; y = y * g
        while len(y): k = min(self.n - i, len(y)); b[i:i + k] += y[:k]; y, i = y[k:], 0
    def mix(self, seats, hall=2.6, wet=.3, warm=6500):
        """seats: name -> (level dB, pan -1..1, hall send, low cut Hz)"""
        dry, send = np.zeros((self.n, 2)), np.zeros((self.n, 2)); f = np.fft.rfftfreq(self.n, 1 / SR) + 1e-6
        for k, b in self.seat.items():
            db, pan, s, lo = seats.get(k, (0, 0, 1, 90)); F = np.fft.rfft(b, axis=0) / np.sqrt(1 + (lo / f) ** 4)[:, None]; b = np.fft.irfft(F, self.n, axis=0); a = (pan + 1) * np.pi / 4; m = b.mean(1, keepdims=True); b = (m + (b - m) * .8) * [np.cos(a) * 1.414, np.sin(a) * 1.414] * 10 ** (db / 20); dry += b; send += b * s
        r = np.random.default_rng(5); t = T(hall); h = np.zeros((int(.022 * SR) + len(t), 2))
        for c in range(2):
            e = filt(r.standard_normal(len(t)), 160, warm) * np.exp(-6.9 * t / hall) + .7 * filt(r.standard_normal(len(t)), 160, 1800) * np.exp(-5.2 * t / hall); e[:int(.05 * SR)] *= np.linspace(.2, 1, int(.05 * SR)); h[-len(t):, c] = e
            for q in range(9): i = int((.012 + .07 * r.random()) * SR); h[i, c] += r.choice([-1, 1]) * 9 * np.exp(-q * .25)
        h /= np.sqrt((h ** 2).sum(0)); H = np.fft.rfft(np.pad(h, ((0, self.n - len(h)), (0, 0))), axis=0); x = dry + wet * np.fft.irfft(np.fft.rfft(send, axis=0) * H, self.n, axis=0)
        # glue: a slow compressor that runs round the loop, a little air, gentle tape rounding
        w = int(.12 * SR); p = np.convolve(np.r_[(x[-w:] ** 2).mean(1), (x ** 2).mean(1)], np.ones(w) / w, 'full')[w:w + self.n]; lv = 10 * np.log10(p + 1e-9); ref = np.percentile(lv, 70); g = 10 ** (-np.maximum(0, lv - ref) * .42 / 20); x = x * g[:, None]
        F = np.fft.rfft(x, axis=0); x = np.fft.irfft(F * (1 + .35 / (1 + (7000 / f) ** 4) - .2 / (1 + ((np.log2(f / 320)) / .6) ** 2))[:, None], self.n, axis=0); x /= np.percentile(np.abs(x), 99.9); return np.tanh(x * .9) * .8


@lru_cache(None)
def I(name):
    V = 'Violin Section/'; return dict(
        violins=lambda: Inst(V + 'susVib', True), vspic=lambda: Inst(V + 'Spic'), vtrem=lambda: Inst(V + 'Trem', True), violas=lambda: Inst('Viola Section/susvib', True), aspic=lambda: Inst('Viola Section/spic'), celli=lambda: Inst('Cello Section/susvib', True), cspic=lambda: Inst('Cello Section/spic'), bass=lambda: Inst('Contrabass/SusVib', True), bspic=lambda: Inst('Contrabass/Spic'), fiddle=lambda: Inst('Solo Violin/Arco Vib', True),
        horns=lambda: Inst('F Horn/sus', True), hstab=lambda: Inst('F Horn/stac'), trumpet=lambda: Inst('Trumpet/sus', True), tstab=lambda: Inst('Trumpet/stac'), bones=lambda: Inst('Trombone/sus', True), bstab=lambda: Inst('Trombone/stac'), tuba=lambda: Inst('Tuba/sus', True), ustab=lambda: Inst('Tuba/stac'),
        flute=lambda: Inst('Flute/susvib', True), oboe=lambda: Inst('Oboe/Vib', True), clarinet=lambda: Inst('Clarinet/susLong', True), bassoon=lambda: Inst('Bassoon/sus', True), recorder=lambda: Inst('Tenor Recorder/SusVib', True),
        zither=lambda: Inst('Dan Tranh/(Normal|Vibrato)'), lute=lambda: Inst('Strumstick/Finger/.*Main'), santur=lambda: Inst('Psaltery.*Pluck'), harp=lambda: Inst('Folk Harp'), grand=lambda: Inst('Concert Harp'), bells=lambda: Inst('Tubular Bells 1'))[name]()
@lru_cache(None)
def D(name):
    return dict(boom=lambda: Hit('BDrumNewhit_v7|bassdrum_hit_ff'), taiko=lambda: Hit('Tom 2/Mallet/.*v[45]', -5), tom=lambda: Hit('Tom 1/Mallet/.*v[45]', -2), snare=lambda: Hit('Snare2-HitSN_v[79]'), ghost=lambda: Hit('Snare2-HitSN_v5'), roll=lambda: Hit('Snare2-rollSN_v5', cut=1.6), rim=lambda: Hit('Snare2-HitNS_v6'), crash=lambda: Hit('cymbal-crash1_ff|cymbal_crash1_ff'), swell=lambda: Hit('susCymb1-cresc-Median'), long=lambda: Hit('susCymb1-cresc-Long'), gong=lambda: Hit('gongHit_f'), anvil=lambda: Hit('Anvil_Hit1_v3', -3), tamb=lambda: Hit('Tamb1-Hit_v2|Tamb1_Hit_v2'), shake=lambda: Hit('Tamb1-Shake', cut=.18),
        dum=lambda: Hit('Darbuka_[12]_hit_vl2', -2), tek=lambda: Hit('Darbuka_[345]_hit_vl2'), daf=lambda: Hit('HDrumL_Hit_v3', -2), slap=lambda: Hit('HDrumS_Hit_v3'), clap=lambda: Hit('Claps/'))[name]()
