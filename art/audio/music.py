"""Seven original loops and two stings for a recorded orchestra. Every melody was written for this game; none is an anthem, folk tune or existing song."""
import numpy as np
from synth import freq, tune, T, SR, filt
from band import *
J = np.random.default_rng(3)
hum = lambda s=.007: float(J.normal(0, s))  # nobody plays exactly on the grid


class Score:
    def __init__(self, seconds, beat, bar, chords, hold=1):
        """chords: one per `hold` bars, 'D2+A2+F3': the first note is the bass"""
        self.S, self.q, self.bar = Stage(seconds), beat, bar; self.C = [[midi(freq(n)) for n in c.split('+')] for c in chords.split() for _ in range(hold)]; assert abs(len(self.C) * bar * beat - seconds) < 1e-6, (len(self.C) * bar * beat, seconds)
    def near(self, bar, lo, n=3):
        """the chord of a bar as n close notes from lo upwards"""
        pc = []; [pc.append(x % 12) for x in self.C[bar % len(self.C)] if x % 12 not in pc]; a = sorted(p + 12 * o for p in pc for o in range(12) if lo <= p + 12 * o); return a[:n]
    def tune(self, seat, inst, notes, bar, g=1., octave=0, vel=.8, slide=0., grow=0.):
        total = tune(notes)[1]
        for b, f, d in tune(notes)[0]:
            if f:
                v = min(1, vel + grow * b / total + J.normal(0, .03)); bend = [(0, -slide), (.09, 0), (99, 0)] if slide and d >= 1 else None
                self.S.add(seat, (bar * self.bar + b) * self.q + hum(.006), I(inst).play(midi(f) + 12 * octave, d * self.q * .97, v, bend), g)
    def hold(self, seat, inst, a, b, lo, n=3, g=1., vel=.5):
        """long chords from bar a to b; a repeated chord is tied"""
        i = a
        while i < b:
            j = i + 1
            while j < b and self.C[j] == self.C[i]: j += 1
            for x in self.near(i, lo, n): self.S.add(seat, i * self.bar * self.q + hum(.012), I(inst).play(x, (j - i) * self.bar * self.q, vel, release=.5), g / n ** .5)
            i = j
    def run(self, seat, inst, a, b, lo, pattern, step, g=1., vel=.7, n=4):
        """broken chords: '0213' picks notes of the chord, '-' rests, capitals of accents by *"""
        for i in range(a, b):
            c = self.near(i, lo, n); k = 0; s = 0
            while k < self.bar - 1e-6:
                ch = pattern[s % len(pattern)]
                if ch != '-': acc = s % max(1, round(1 / step)) == 0; self.S.add(seat, (i * self.bar + k) * self.q + hum(.005), I(inst).play(c[int(ch) % len(c)], step * self.q * .9, min(1, vel + (.18 if acc else 0) + J.normal(0, .05)), release=.18 if 'spic' in inst else None), g * (1 if acc else .78))
                k += step; s += 1
    def low(self, seat, inst, a, b, pattern, step, g=1., vel=.8, octave=0, fifth=False):
        for i in range(a, b):
            for s, ch in enumerate(pattern):
                if ch != '.': self.S.add(seat, (i * self.bar + s * step) * self.q + hum(.005), I(inst).play(self.C[i % len(self.C)][0] + 12 * octave + (7 if ch == '5' else 12 if ch == '8' else 0), step * self.q * (.9 if ch != '=' else 3), vel), g * (1.15 if ch == 'X' else .85))
    def stab(self, a, b, pattern, step, g=1., vel=.9, lo=50):
        for i in range(a, b):
            for s, ch in enumerate(pattern):
                if ch != '.':
                    for inst, l, n, k in (('bstab', lo - 5, 2, .8), ('hstab', lo + 5, 2, .7), ('ustab', 30, 1, .8)) + ((('tstab', lo + 14, 2, .5),) if ch == 'X' else ()):
                        for x in self.near(i, l, n): self.S.add('brass', (i * self.bar + s * step) * self.q + hum(.006), I(inst).play(x, step * self.q * 1.6, vel), g * k)
    def beat(self, seat, drum, a, b, pattern, step, g=1., pitch=0.):
        """X loud, x normal, o soft"""
        p = pattern.replace(' ', '')
        for i in range(a, b):
            for s, ch in enumerate(p):
                if ch != '.': self.S.add(seat, (i * self.bar + s * step) * self.q + hum(.004), D(drum).play({'X': 1., 'x': .68, 'o': .36}[ch] * (1 + J.normal(0, .05)), pitch + J.normal(0, .15)), g)
    def hit(self, seat, drum, bar, beat=0., g=1., pitch=0.): self.S.add(seat, (bar * self.bar + beat) * self.q, D(drum).play(1, pitch), g)
    def into(self, bar, g=.8, drum='swell'):
        """a cymbal that swells and breaks exactly on the bar"""
        y = D(drum).play(1); e = np.convolve((y ** 2).mean(1), np.ones(4410) / 4410, 'same'); self.S.add('metal', bar * self.bar * self.q - e.argmax() / SR, y, g)
    def pulse(self, a, b, pattern, step, g=.5, cut=420):
        """a dark synthetic bass under the orchestra, moving with the drums"""
        for i in range(a, b):
            f = 440 * 2 ** ((self.C[i % len(self.C)][0] - 69) / 12)
            while f > 62: f /= 2
            while f < 32: f *= 2
            for s, ch in enumerate(pattern):
                if ch == '.': continue
                d = step * self.q * 1.05; t = T(d); y = sum(np.sin(2 * np.pi * f * k * t * (1 + dt)) / k for k in range(1, 9) for dt in (-.002, .002)); y = np.tanh(filt(y, None, cut) * .8) * np.minimum(1, t / .008) * np.minimum(1, (d - t) / .03) * np.exp(-t * 1.3 / d); self.S.add('synth', (i * self.bar + s * step) * self.q, np.repeat(y[:, None], 2, 1) * .16, g * (1.2 if ch == 'X' else .8))
    def strings(self, a, b, g=1., vel=.5, high=True):
        for i in range(a, b): self.S.add('bass', i * self.bar * self.q, I('bass').play(self.C[i % len(self.C)][0] - (12 if self.C[i % len(self.C)][0] > 43 else 0), self.bar * self.q, vel), g * .9)
        if high: self.hold('violins', 'violins', a, b, 64, 3, g, vel)
    def epic(self, a, b, big, small, step, g=1.):
        self.beat('drums', 'boom', a, b, big.replace('x', '.'), step, 1.1 * g); self.beat('drums', 'taiko', a, b, big, step, .9 * g); self.beat('toms', 'tom', a, b, small, step, .6 * g)
    def fill(self, bar, g=.8):
        """a run of drums across the last two beats before the bar"""
        for s in range(8): self.S.add('toms', (bar * self.bar - 2 + s / 4) * self.q, D('taiko' if s % 2 else 'tom').play(.45 + .07 * s, 3 - s * .6), g)


# level dB, pan, hall, low cut
SEATS = dict(violins=(-3, -.4, 1, 180), vspic=(-3, -.45, .8, 180), violas=(-4, .15, 1, 130), aspic=(-4, .2, .8, 130), celli=(-3, .35, .9, 70), cspic=(-2, .35, .7, 70), bass=(-3, .45, .6, 35), bspic=(-2, .4, .5, 35), brass=(-3, .15, 1.1, 60), horns=(-2, -.25, 1.3, 90), trumpet=(-5, .25, 1.1, 180), bones=(-4, .4, 1, 60),
             drums=(-1, 0, .7, 32), toms=(-4, -.1, .8, 60), snare=(-8, .1, .7, 150), metal=(-12, .1, .9, 250), synth=(-6, 0, .1, 32), solo=(0, -.05, .9, 200), solo2=(-2, .2, 1, 200), pluck=(-3, -.2, .6, 110), pluck2=(-5, .3, .6, 110), hand=(-4, .12, .5, 60), hand2=(-6, -.25, .5, 150), bells=(-7, -.2, 1.2, 120), small=(-14, .35, .5, 900))


def lobby():
    """The theme of the game. D minor, dark and wide; a two-note call that grows into a full march."""
    s = Score(64, .5, 4, 'D2+A2+F3 Bb1+F2+D3 F2+C3+A3 C2+G2+E3 D2+A2+F3 Bb1+F2+D3 G1+D3+Bb3 A1+E3+C#4 D2+A2+F3 F2+C3+A3 C2+G2+E3 G1+D3+Bb3 Bb1+F2+D3 C2+G2+E3 A1+E3+D4 A1+E3+C#4', 2)
    CALL = '-/8 | A3/1 D4/7 | -/8 | G3/1 C4/7'; A = 'A3/1 D4/3 | E4/1 F4/3 | F4/1 Bb4/3 | A4/2 F4/2 | G4/1 Bb4/3 | A4/1 G4/3 | E4/2 G4/2 | A4/4'
    B = 'D5/3 C5/1 | A4/4 | C5/3 A4/1 | F4/2 A4/2 | G4/2 C5/2 | E5/4 | D5/3 Bb4/1 | G4/2 Bb4/2'; E = 'D5/2 F5/2 | D5/1 Bb4/3 | E5/2 G5/2 | E5/1 C5/3 | A5/4 | G5/2 E5/2 | C#5/4 | E5/2 A4/2'
    s.tune('horns', 'horns', CALL, 0, 1.0, 0, .55); s.tune('pluck', 'grand', 'D5/2 A4/2 F4/2 A4/2 | D5/2 Bb4/2 F4/2 Bb4/2 | C5/2 A4/2 F4/2 A4/2 | C5/2 G4/2 E4/2 G4/2', 0, .7, 0, .6)
    s.strings(0, 8, .6, .3, False); s.strings(8, 16, .8, .45, False); s.strings(16, 32, 1., .8)
    s.run('cspic', 'cspic', 0, 32, 38, '0012001200120123', .25, .75, .55); s.run('aspic', 'aspic', 8, 32, 57, '0121', .25, .55, .6); s.run('vspic', 'vspic', 16, 32, 69, '02120312', .25, .55, .7); s.low('bspic', 'bspic', 8, 32, 'X..x..x.', .5, .9)
    s.tune('horns', 'horns', A, 8, 1.15, 0, .75, grow=.2); s.tune('celli', 'celli', A, 8, .6, 0, .7)
    s.tune('horns', 'horns', B, 16, 1.2, -1, .95); s.tune('violins', 'violins', B, 16, 1.2, 0, .9); s.tune('trumpet', 'trumpet', B, 16, .8, 0, .8)
    s.tune('violins', 'violins', E, 24, 1.3, 0, 1.); s.tune('trumpet', 'trumpet', E, 24, 1.0, -1, 1.); s.tune('horns', 'horns', E, 24, 1.3, -1, 1.); s.tune('bones', 'bones', 'D3/8 | E3/8 | A3/8 | G3/4 E3/4', 24, .9, 0, .9)
    s.stab(12, 16, 'x.......', .5, .5, .6); s.stab(16, 32, 'X..x..x.', .5, .62)
    s.epic(16, 24, 'X.....x.X...x...', '..o.x.o...o.x.oo', .25); s.epic(24, 32, 'X..x..X.X..x.xX.', 'o.x.xoo.o.x.xoxx', .25, 1.1)
    s.beat('snare', 'ghost', 16, 32, 'o.oox.o.o.oox.oo', .25, .8); s.beat('snare', 'snare', 24, 32, '....x.......x...', .25, .8); s.pulse(8, 32, 'X.x.x.x.', .5, .55)
    for b in (8, 16, 24): s.into(b, .9); s.hit('metal', 'crash', b, 0, 1.); s.fill(b)
    s.hit('metal', 'crash', 28, 0, .8); s.hit('metal', 'gong', 0, 0, .9); s.into(32, .5); return s.S.mix(SEATS, 3.1, .42)


def iran():
    """Shur on D with a true quarter-tone second. 6/8: struck strings and a reed-like flute over goblet and frame drums, the orchestra rising behind them."""
    A = 'G4/3 F4/1 G4/1 F4/1 | Ek4/2 F4/1 Ek4/1 D4/2 | F4/2 G4/1 F4/1 Ek4/1 D4/1 | D4/6'; A2 = 'D4/2 F4/1 G4/3 | A4/2 Bb4/1 A4/1 G4/2 | G4/1 A4/1 G4/1 F4/1 G4/1 F4/1 | G4/6'
    B = 'C5/3 Bb4/1 C5/1 Bb4/1 | A4/2 Bb4/1 A4/1 G4/2 | Bb4/2 A4/1 G4/1 A4/1 G4/1 | F4/3 G4/3'; B2 = 'A4/2 G4/1 F4/3 | G4/2 F4/1 Ek4/3 | F4/1 Ek4/1 D4/1 C4/1 Ek4/1 F4/1 | D4/6'
    H = 'D2+A2+D3 D2+A2+D3 Bb1+F2+D3 D2+A2+D3 D2+A2+D3 F2+C3+F3 G1+D3+G3 G1+D3+G3 C2+G2+C3 F2+C3+F3 G1+D3+G3 F2+C3+F3 F2+C3+F3 C2+G2+C3 Bb1+F2+D3 D2+A2+D3 '
    s = Score(64, 1 / 3, 6, H * 2)
    for p, m in enumerate([A, A2, B, B2] * 2):
        soft = p < 2
        if p not in (4, 5):
            s.tune('pluck', 'santur', m, p * 4, 1.15, 1, .75); s.tune('pluck2', 'zither', m, p * 4, .75, 0, .7)
            for b, f, d in tune(m)[0]: # riz: long notes shiver
                if d >= 3:
                    for q in range(3, int(d * 4)): s.S.add('pluck', (p * 24 + b + q / 4) * s.q + hum(), I('santur').play(midi(f) + 12, .25, .4), .32 * np.sin(np.pi * q / (d * 4)) + .1)
        if p in (4, 5, 6, 7): s.tune('solo', 'recorder', m, p * 4, 1.25, 1 if p < 6 else 0, .9, .6)
        if p in (2, 3, 6, 7): s.tune('violins', 'violins', m, p * 4, .75 if p < 4 else 1.15, 0, .6 if p < 4 else .95, .3); s.tune('celli', 'celli', m, p * 4, .6, -1, .7)
        if p in (6, 7): s.tune('horns', 'horns', m, p * 4, .9, -1, .85)
    s.run('pluck2', 'lute', 0, 32, 50, '0-1021', 1, .6, .55); s.strings(0, 8, .5, .3, False); s.strings(8, 16, .75, .5, False); s.strings(16, 24, .6, .4); s.strings(24, 32, 1., .8)
    s.beat('hand', 'dum', 2, 32, 'X..x..', 1, 1.); s.beat('hand2', 'tek', 2, 32, '..x.xo', 1, .8); s.beat('hand2', 'tek', 8, 32, '.o.o..o..o.o', .5, .55); s.beat('hand', 'daf', 4, 32, 'x..o..', 1, .8); s.beat('small', 'tamb', 8, 32, 'o.ox.o', 1, .9)
    s.epic(8, 16, 'X.....', '...x.o', 1, .7); s.epic(24, 32, 'X..X.x', '.oxoxx', 1, 1.); s.run('cspic', 'cspic', 8, 16, 38, '0-0101', 1, .7, .7); s.run('cspic', 'cspic', 24, 32, 38, '001010010101', .5, .75, .8); s.low('bspic', 'bspic', 8, 32, 'X..x..', 1, .8); s.stab(24, 32, 'X..x..', 1, .5); s.pulse(8, 32, 'X..x.x', 1, .4)
    for b in (8, 24): s.into(b, .8); s.hit('metal', 'crash', b, 0, .8); s.fill(b, .6)
    s.into(16, .5); s.hit('metal', 'gong', 16, 0, .6); return s.S.mix({**SEATS, 'pluck': (-1, -.2, .7, 200)}, 2.7, .36)


def usa():
    """D major, 4/4 at 80: snare cadence, broad horns and trumpets, a wide prairie of strings."""
    H = 'D2+A2+F#3 D2+A2+F#3 G1+D3+B3 D2+A2+F#3 B1+F#3+D4 G1+D3+B3 A1+E3+D4 A1+E3+C#4 G1+D3+B3 F#2+D3+A3 E2+B2+G3 A1+E3+C#4 B1+F#3+D4 F#1+C#3+A3 G1+D3+B3 A1+E3+C#4 D2+A2+F#3 C2+G2+E3 G1+D3+B3 D2+A2+F#3 B1+F#3+D4 G1+D3+B3 A1+E3+D4 A1+E3+C#4'
    s = Score(72, .75, 4, H); I1 = 'A3/1.5 D4/.5 F#4/2 | E4/4 | D4/1.5 G4/.5 B4/2 | A4/4 | F#4/1.5 G4/.5 A4/2 | B4/3 A4/1 | G4/2 E4/2 | C#4/4'
    H1 = 'B4/3 A4/1 | A4/2 F#4/2 | G4/1.5 F#4/.5 E4/2 | C#4/1 E4/3 | F#4/3 E4/1 | C#4/2 A3/2 | B3/1 D4/1 G4/2 | E4/2 A4/2'; H2 = 'D5/1.5 A4/.5 F#4/1 D5/1 | E5/3 G5/1 | D5/2 B4/1 D5/1 | A4/2 D5/2 | F#5/1.5 E5/.5 D5/2 | G5/2 F#5/1 E5/1 | D5/3 E5/1 | C#5/2 E5/2'
    s.tune('trumpet', 'trumpet', I1, 0, 1.2, 0, .6); s.tune('horns', 'horns', 'D3/8 | G3/4 | F#3/4 | F#3/4 | G3/4 | A3/8', 0, .8, 0, .5)
    s.tune('horns', 'horns', H1, 8, 1.3, 0, .8); s.tune('celli', 'celli', H1, 8, .7, -1, .8); s.tune('violins', 'violins', H2, 16, 1.3, 0, 1.); s.tune('trumpet', 'trumpet', H2, 16, 1.05, 0, 1.); s.tune('horns', 'horns', H2, 16, 1.2, -1, 1.)
    s.strings(0, 8, .7, .4, False); s.strings(8, 16, .9, .6); s.strings(16, 24, 1., .85); s.run('pluck', 'grand', 0, 16, 62, '0123', .5, .5, .5); s.run('aspic', 'aspic', 8, 24, 57, '0120', .25, .55, .6); s.run('vspic', 'vspic', 16, 24, 69, '01210212', .25, .55, .7); s.low('cspic', 'cspic', 4, 24, 'X..x..x.', .5, .9, octave=1); s.low('bspic', 'bspic', 8, 24, 'X..x..x.', .5, .8)
    s.beat('snare', 'ghost', 0, 24, 'x..oo.o.x.oox.oo', .25, .9); s.beat('snare', 'snare', 8, 24, '....X.......X..x', .25, .7); s.beat('drums', 'boom', 4, 8, 'x.......', .5, .8); s.epic(8, 16, 'X.....x.', '..o...o.', .5, .75); s.epic(16, 24, 'X.....x.X..x....', '....x..o....x.oo', .25, 1.); s.stab(16, 24, 'X.....x.', .5, .6); s.stab(12, 16, 'x.......', .5, .45); s.pulse(8, 24, 'x.x.x.x.', .5, .4)
    for b in (8, 16): s.into(b, .9); s.hit('metal', 'crash', b, 0, 1.); s.fill(b, .7)
    s.hit('metal', 'crash', 20, 0, .8); s.beat('snare', 'roll', 7, 8, '..x.', 1, .5); s.beat('snare', 'roll', 15, 16, '..x.', 1, .5); return s.S.mix(SEATS, 2.9, .38)


def china():
    """Pentatonic on G, 4/4 at 120 felt in halves: long zither, bamboo-like flute, a sliding fiddle, great drums and gongs."""
    H = 'E2+B2+G3 G1+D3+B3 D2+A2+E3 A1+E3+D4 G1+D3+B3 D2+A2+E3 E2+B2+G3 G1+D3+A3 D2+A2+F#3 B1+F#3+D4 G1+D3+B3 A1+E3+B3 E2+B2+G3 C2+G2+E3 D2+A2+E3 G1+D3+B3'
    s = Score(64, .5, 8, H); M = 'E4/3 D4/1 B3/4 | D4/2 E4/2 G4/4 | A4/2 G4/1 E4/1 D4/4 | B3/2 D4/2 A3/4'; F = 'B4/4 D5/2 B4/2 | A4/6 G4/2 | E4/2 G4/2 A4/2 D5/2 | B4/8'; G = 'F#5/4 E5/2 D5/2 | B4/4 A4/4 | B4/2 D5/2 E5/2 F#5/2 | E5/8'; Z = 'E5/3 D5/1 B4/2 A4/2 | G4/2 A4/2 E5/4 | D5/2 E5/2 B4/2 A4/2 | G4/4 D5/4'
    s.tune('pluck', 'zither', M, 0, 1.3, 1, .8); s.tune('solo', 'flute', F, 4, 1.2, 0, .8, .35); s.tune('pluck', 'zither', F, 4, .5, 0, .6); s.tune('solo2', 'fiddle', G, 8, 1.3, 0, .8, 1.); s.tune('violins', 'violins', G, 8, .7, 0, .7)
    s.tune('violins', 'violins', Z, 12, 1.2, 0, 1.); s.tune('solo', 'flute', Z, 12, .9, 1, .9, .3); s.tune('horns', 'horns', Z, 12, 1.1, -1, .95); s.tune('pluck', 'zither', Z, 12, .8, 0, .9)
    s.run('pluck2', 'grand', 0, 16, 55, '0123432112343210', .5, .55, .5, 5); s.run('pluck', 'zither', 4, 16, 62, '0-120-13', .5, .4, .5, 5)
    for i in range(3, 16, 4): # a sweep across the strings
        for k, n in enumerate('E6 D6 B5 A5 G5 E5 D5 B4 A4 G4 E4 D4'.split()): s.S.add('pluck', (i * 8 + 5.6 + k * .2) * .5, I('zither').play(midi(freq(n)), 1.2, .5 + .03 * k), .4)
    s.strings(0, 8, .6, .35, False); s.strings(8, 12, .8, .55); s.strings(12, 16, 1., .85); s.run('cspic', 'cspic', 4, 16, 40, '0-010-01', .5, .7, .7); s.run('aspic', 'aspic', 8, 16, 57, '0121', .5, .55, .7); s.low('bspic', 'bspic', 8, 16, 'X..x..x.', 1, .8)
    s.beat('drums', 'taiko', 0, 4, 'X......o', 1, .8); s.epic(4, 8, 'X.....x.X.......', '....o..o....o.oo', .5, .8); s.epic(8, 12, 'X..x..x.X..x....', '....x.o...o.x.oo', .5, .9); s.epic(12, 16, 'X..x..X.X..x.xX.', 'x.oox.oox.oox.xx', .5, 1.15); s.beat('hand2', 'rim', 8, 16, '..o.o.x...o.o.xo', .5, .5); s.stab(12, 16, 'X.....x.X.......', .5, .5); s.pulse(4, 16, 'x...x...x..x....', .5, .4)
    for b in (0, 8, 12): s.hit('metal', 'gong', b, 0, 1.1)
    for b in (8, 12): s.into(b, .8); s.fill(b, .7); s.hit('metal', 'crash', b, 0, .7)
    return s.S.mix({**SEATS, 'pluck': (0, -.2, .7, 120), 'toms': (-3, -.1, .8, 60)}, 3., .4)


def russia():
    """B minor, 4/4 at 75: heavy low brass and basses, tolling bells, a long line that passes from bassoon to the whole orchestra."""
    H = 'B1+F#3+D4 B1+F#3+D4 E2+B2+G3 F#2+C#3+A#3 B1+F#3+D4 G1+D3+B3 D2+A2+F#3 E2+B2+G3 C2+G2+E3 F#1+C#3+A#3 B1+F#3+D4 G1+D3+B3 E2+B2+G3 A1+E3+C#4 D2+A2+F#3 G1+D3+B3 E2+B2+G3 F#1+B2+D3 F#1+C#3+A#3 B1+F#3+D4'
    s = Score(64, .8, 4, H); P = ['F#4/3 G4/1 | F#4/2 D4/2 | E4/1 G4/1 B4/2 | A#4/3 C#5/1 | B4/4', 'B4/2 D5/2 | A4/3 F#4/1 | G4/2 B4/1 G4/1 | E4/2 G4/2 | F#4/4', 'D5/3 C#5/1 | B4/2 G4/2 | E5/2 D5/1 B4/1 | C#5/3 A4/1 | D5/4', 'B4/2 G4/1 B4/1 | G4/2 E4/2 | D4/1 F#4/1 B4/2 | A#4/2 F#4/2 | B3/4']
    s.tune('solo', 'bassoon', P[0], 0, 1.2, -1, .8); s.tune('celli', 'celli', P[0], 0, .8, -1, .6); s.tune('solo', 'clarinet', P[1], 5, 1., 0, .8); s.tune('violas', 'violas', P[1], 5, .9, 0, .7); s.tune('horns', 'horns', P[1], 5, .8, -1, .7)
    s.tune('violins', 'violins', P[2], 10, 1.3, 0, 1.); s.tune('horns', 'horns', P[2], 10, 1.3, -1, 1.); s.tune('trumpet', 'trumpet', P[2], 10, .8, 0, .9); s.tune('violins', 'violins', P[3], 15, 1.2, 0, .95); s.tune('bones', 'bones', P[3], 15, 1.2, -1, .95); s.tune('horns', 'horns', P[3], 15, 1.1, 0, .9)
    for b, f, d in tune(P[1])[0]: # plucked strings shiver over the second phrase
        for q in range(int(d * 6)): s.S.add('pluck', (20 + b + q / 6) * .8 + hum(), I('lute').play(midi(f), .12, .55 + .2 * np.sin(np.pi * q / (d * 6))), .42)
    s.strings(0, 5, .7, .4, False); s.strings(5, 10, .8, .5, False); s.strings(10, 20, 1.05, .9); s.hold('bones', 'bones', 5, 20, 47, 2, .7, .6)
    for i in range(20): s.S.add('brass', i * 3.2, I('tuba').play(s.C[i][0], 3., .5 if i < 10 else .9), .8)
    s.low('cspic', 'cspic', 0, 20, 'X.x.5.x.', .5, .9, octave=1); s.low('bspic', 'bspic', 5, 20, 'X...5...', .5, .9); s.run('aspic', 'aspic', 10, 20, 54, '0120', .25, .6, .8); s.run('vspic', 'vspic', 10, 20, 66, '0210', .25, .5, .8)
    s.beat('drums', 'taiko', 0, 5, 'X...x...', .5, .7); s.epic(5, 10, 'X...x.x.', '..o...oo', .5, .8); s.epic(10, 20, 'X...x...X..xx...', 'o.x.o.xxo.x.oxxx', .25, 1.1); s.beat('snare', 'ghost', 5, 20, 'x.oox.o.x.oox.oo', .25, .8); s.beat('snare', 'snare', 10, 20, '....X.......X...', .25, .7); s.beat('metal', 'anvil', 10, 20, '....x...', .5, .8); s.stab(10, 20, 'X...x.x.', .5, .65); s.pulse(5, 20, 'X.x.x.x.', .5, .45)
    for i in (0, 5, 10, 15): s.S.add('bells', i * 3.2, I('bells').play(midi(freq('B4')), 4, .9), 1.); s.S.add('bells', i * 3.2 + 1.6, I('bells').play(midi(freq('F#4')), 3, .7), .6)
    for b in (5, 10, 15): s.into(b, .8); s.hit('metal', 'crash', b, 0, .9); s.fill(b, .8)
    return s.S.mix(SEATS, 3.2, .4)


def israel():
    """E Dorian in 7/8 (3+2+2): plucked lute, clarinet and solo fiddle over goblet drum and claps, driving strings beneath."""
    a = 'B3/3 E4/2 D4/2 | B3/3 A3/2 B3/2 | D4/2 E4/1 F#4/2 E4/2 | B3/7'; b = 'G4/3 F#4/2 E4/2 | D4/3 B3/4 | C#4/2 D4/1 E4/2 C#4/2 | B3/7'; c = 'B4/5 A4/2 | G4/3 F#4/2 A4/2 | E4/7 | D4/3 F#4/4'; d = 'G4/3 B4/2 D5/2 | C#5/5 A4/2 | B4/3 F#4/2 G4/2 | E4/7'
    H = dict(a='E2+B2+G3 G1+D3+B3 D2+A2+F#3 E2+B2+G3', b='E2+B2+G3 B1+F#3+D4 A1+E3+C#4 B1+F#3+D4', c='G1+D3+B3 E2+B2+G3 A1+E3+C#4 D2+A2+F#3', d='E2+B2+G3 A1+E3+C#4 B1+F#3+D4 E2+B2+G3')
    form = 'ababcdcdab'; s = Score(70, .25, 7, ' '.join(H[x] for x in form)); M = dict(a=a, b=b, c=c, d=d)
    for p, x in enumerate(form):
        if x in 'ab': s.tune('pluck', 'lute', M[x], p * 4, 1.4, 0, .85); s.tune('pluck2', 'santur', M[x], p * 4, .5, 1, .6)
        if p in (2, 3): s.tune('solo', 'clarinet', M[x], p * 4, .8, 1, .7, .4)
        if p in (4, 5): s.tune('solo', 'clarinet', M[x], p * 4, 1.3, 0, .9, .5)
        if p in (6, 7): s.tune('solo2', 'fiddle', M[x], p * 4, 1.3, 0, 1., .5); s.tune('violins', 'violins', M[x], p * 4, 1., 0, .9); s.tune('horns', 'horns', M[x], p * 4, .9, -1, .85)
        if p in (8, 9): s.tune('violins', 'violins', M[x], p * 4, 1.1, 1, 1.); s.tune('horns', 'horns', M[x], p * 4, 1.2, 0, 1.); s.tune('solo', 'clarinet', M[x], p * 4, .8, 1, 1., .4)
    s.strings(0, 16, .5, .35, False); s.strings(16, 24, .8, .5, False); s.strings(24, 40, 1., .85)
    s.beat('hand', 'dum', 2, 40, 'X..x.o.', 1, 1.05); s.beat('hand2', 'tek', 2, 40, '..ox.xo', 1, .9); s.beat('hand2', 'tek', 16, 40, '.o.o.o...o...o', .5, .5); s.beat('small', 'tamb', 8, 40, 'x.ox.x.', 1, 1.); s.beat('hand2', 'clap', 16, 40, '...x.x.', 1, .7)
    s.low('cspic', 'cspic', 8, 40, 'X..x.x.', 1, .9, octave=1); s.low('bspic', 'bspic', 8, 40, 'X..x.x.', 1, .8); s.run('aspic', 'aspic', 16, 40, 57, '0121021', 1, .6, .7); s.run('vspic', 'vspic', 24, 40, 69, '01020120102012', .5, .45, .75); s.epic(8, 24, 'X......', '...o.o.', 1, .7); s.epic(24, 40, 'X..x.x.', '.oox.xo', 1, 1.); s.stab(24, 40, 'X..x.x.', 1, .5); s.pulse(8, 40, 'X..x.x.', 1, .5)
    for q in (8, 16, 24, 32): s.into(q, .6); s.hit('metal', 'crash', q, 0, .7)
    s.fill(24, .7); s.fill(32, .7); return s.S.mix(SEATS, 2.2, .32)


def ukraine():
    """D Dorian with a raised fourth, 3/4 at 80: a many-stringed harp, a folk flute, low fiddles, then a storm of strings and horns."""
    P = ['A4/2 G#4/.5 A4/.5 | F4/2 D4/1 | E4/1 G#4/1 B4/1 | A4/3', 'C5/2 B4/1 | A4/1 F4/1 G#4/1 | E4/1.5 F4/.5 E4/1 | D4/3', 'F5/2 E5/1 | C5/2 A4/1 | B4/1 C5/1 D5/1 | A4/3', 'D5/1 C5/1 B4/1 | A4/2 F4/1 | G#4/1 A4/1 E4/1 | D4/3']
    H = 'D2+A2+F3 D2+A2+F3 E2+B2+G#3 A1+E3+C4 A1+E3+C4 D2+A2+F3 E2+B2+G#3 D2+A2+F3 F2+C3+A3 A1+E3+C4 E2+B2+G#3 A1+E3+C4 D2+A2+F3 F2+C3+A3 E2+B2+G#3 D2+A2+F3 '; s = Score(72, .75, 3, H * 2)
    for p in range(8):
        m, b = P[p % 4], p * 4
        if p < 2: s.tune('solo', 'recorder', m, b, 1.2, 1, .8, .3)
        if p in (2, 3): s.tune('solo', 'flute', m, b, 1.1, 0, .8, .2); s.tune('violas', 'violas', m, b, .9, 0, .7)
        if p in (4, 5): s.tune('solo2', 'fiddle', m, b, 1.4, 0, .9, .5); s.tune('celli', 'celli', m, b, .8, -1, .8)
        if p in (6, 7): s.tune('violins', 'violins', m, b, 1.35, 0, 1.); s.tune('horns', 'horns', m, b, 1.35, -1, 1.); s.tune('trumpet', 'trumpet', m, b, .85, 0 if p == 6 else 0, .9); s.tune('solo', 'recorder', m, b, .7, 1, 1.)
    s.run('pluck', 'harp', 0, 32, 50, '024542', .5, .95, .65, 6); s.run('pluck2', 'grand', 8, 32, 62, '013210', .5, .5, .55, 5)
    s.strings(0, 8, .55, .35, False); s.strings(8, 16, .8, .5, False); s.strings(16, 24, .9, .6); s.strings(24, 32, 1.05, .9); s.low('cspic', 'cspic', 8, 32, 'X.x.xx', .5, .85, octave=1); s.low('bspic', 'bspic', 8, 32, 'X..x..', .5, .8); s.run('aspic', 'aspic', 16, 32, 57, '012012', .25, .55, .7); s.run('vspic', 'vspic', 24, 32, 69, '021', .25, .5, .8)
    s.beat('hand', 'daf', 4, 32, 'X.o.xo', .5, .9); s.beat('small', 'tamb', 8, 32, 'o.xox.', .5, .9); s.epic(8, 16, 'X.....', '..o.o.', .5, .7); s.epic(16, 24, 'X..x..', '..x.xo', .5, .85); s.epic(24, 32, 'X..x..X..x.x', 'o.xox.o.xoxx', .25, 1.1); s.beat('snare', 'ghost', 16, 32, 'x.oox.oox.oo', .25, .7); s.stab(24, 32, 'X..x.x', .5, .6); s.pulse(8, 32, 'X.x.x.', .5, .4)
    for b in (8, 16, 24): s.into(b, .75); s.hit('metal', 'crash', b, 0, .85); s.fill(b, .7)
    return s.S.mix(SEATS, 2.8, .37)


def _sting(d, f): s = Stage(d + 5); f(s); x = s.mix(SEATS, 2.6, .4)[:int(d * SR)]; return x * np.minimum(1, (d - T(d)) / 1.4)[:, None]
def _line(s, seat, inst, notes, q, g, o=0, v=1.):
    for b, f, d in tune(notes)[0]:
        if f: s.add(seat, b * q, I(inst).play(midi(f) + 12 * o, d * q, v), g)
def victory():
    def f(s):
        m = 'D4/1 A4/1 G4/.5 A4/.5 B4/1 F#5/6'
        for seat, i, g, o in (('trumpet', 'trumpet', 1.2, 0), ('horns', 'horns', 1.3, -1), ('violins', 'violins', 1.1, 0)): _line(s, seat, i, m, .42, g, o)
        for t, c in ((0, 'D2 A2 F#3'), (2, 'G2 D3 B3'), (4, 'D2 A2 D3 F#3 A3')):
            for n in c.split(): s.add('brass', t * .42, I('bones').play(midi(freq(n)), .8 if t < 4 else 2.6, 1.), .6)
        for t, g in ((0, .9), (1, .5), (2, .9), (3, .5), (3.33, .6), (3.66, .7), (4, 1.3)): s.add('drums', t * .42, D('boom').play(1), g); s.add('toms', t * .42, D('taiko').play(1), g * .8)
        s.add('metal', 4 * .42, D('crash').play(1), 1.4); s.add('snare', .84, D('roll').play(1), .8)
    return _sting(5.5, f)
def defeat():
    def f(s):
        for seat, i, g, o in (('celli', 'celli', 1.3, 0), ('horns', 'horns', 1., -1), ('violas', 'violas', 1., 0)): _line(s, seat, i, 'G3/1.5 F3/.5 Eb3/2 D3/1 C3/6', .5, g, o, .7)
        for t, c in ((0, 'C2 G2 Eb3'), (2, 'Ab1 Eb3 C4'), (5, 'C2 G2 C3 Eb3')):
            for n in c.split(): s.add('brass', t * .5, I('bones').play(midi(freq(n)), 1. if t < 5 else 2.6, .5), .5)
        for t, g in ((0, .8), (2, .7), (5, 1.1)): s.add('drums', t * .5, D('boom').play(1), g)
        s.add('metal', 2.5, D('gong').play(1), 1.2); s.add('bells', 2.5, I('bells').play(midi(freq('C4')), 4, .8), .8)
    return _sting(6., f)


LOOPS = dict(iran=iran, usa=usa, china=china, russia=russia, israel=israel, ukraine=ukraine, lobby=lobby)
STINGS = dict(victory=victory, defeat=defeat)
