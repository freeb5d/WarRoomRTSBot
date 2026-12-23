"""Original loops. Melodies below were written for this game; none is an anthem, folk tune or existing song."""
import numpy as np
from synth import *


def lead(L, inst, notes, at, beat, g, octave=1., legato=.95):
    for b, f, d in tune(notes)[0]:
        if f: L.add((at + b) * beat, inst(f * octave, d * beat * legato), g)


def chords(L, names, at, bars, beat, g, inst=pad):
    """names: 'D2+A2+F3 G2+...' one chord per bar, equal neighbours are held"""
    names, i = names.split(), 0
    while i < len(names):
        j = i
        while j < len(names) and names[j] == names[i]: j += 1
        for n in names[i].split('+'): L.add((at + i * bars) * beat, inst(freq(n), (j - i) * bars * beat), g)
        i = j


def iran():
    """Shur on D with a true quarter-tone second (E koron). 6/8, santur with rolls, ney, frame drum with rings."""
    e, L, k = 1 / 3, Loop(64), 24
    A = 'G4/3 F4/1 G4/1 F4/1 | Ek4/2 F4/1 Ek4/1 D4/2 | F4/2 G4/1 F4/1 Ek4/1 D4/1 | D4/6'
    A2 = 'D4/2 F4/1 G4/3 | A4/2 Bb4/1 A4/1 G4/2 | G4/1 A4/1 G4/1 F4/1 G4/1 F4/1 | G4/6'
    B = 'C5/3 Bb4/1 C5/1 Bb4/1 | A4/2 Bb4/1 A4/1 G4/2 | Bb4/2 A4/1 G4/1 A4/1 G4/1 | F4/3 G4/3'
    B2 = 'A4/2 G4/1 F4/3 | G4/2 F4/1 Ek4/3 | F4/1 Ek4/1 D4/1 C4/1 Ek4/1 F4/1 | D4/6'
    H = ['D2+A2+D3 D2+A2+D3 Bb2+F3 D2+A2+D3', 'D2+A2+D3 F2+C3 G2+D3 G2+D3', 'C2+G2+C3 F2+C3 G2+D3 F2+C3', 'F2+C3 C2+G2+C3 Bb2+F3 D2+A2+D3']
    def santur(f, v, d=.5): return v * pluck(round(f, 3), d, .11, 1.15, 1.1, (-5., 0., 4.), .25)
    for p, (m, h) in enumerate(zip([A, A2, B, B2, A, A2, B, B2], H * 2)):
        chords(L, h, p * k, 6, e, .05)
        for i, ch in enumerate(h.split()):  # low plucked drone, open fifths
            r = freq(ch.split('+')[0]) * 2
            for b, f, v in [(0, r, .22), (2, r * 1.5, .1), (3, r * 2, .13), (5, r * 1.5, .1)]:
                L.add((p * k + i * 6 + b) * e, v * pluck(round(f, 3), .6, .2, .5, 1.4))
        for b, f, d in tune(m)[0]:
            t = (p * k + b) * e
            if p in (4, 5):
                L.add(t, ney(f, d * e * .97), .30)
                if d >= 2: L.add(t + e, santur(f * 2, .06))
            else:
                L.add(t, santur(f, .34))
                if d >= 3:  # riz: a soft roll that swells and fades
                    n = int(d * e / .085)
                    for q in range(2, n): L.add(t + q * .085, santur(f if q % 2 else f * (2 if d == 6 else 1), .13 * np.sin(np.pi * q / n) + .03))
            if p in (6, 7): L.add(t, ney(f / 2, d * e * .97), .16)
        for bar in range(4):
            if p == 0 and bar < 2: continue
            t = (p * k + bar * 6) * e
            for b, f, g in [(0, 78, .34), (3, 92, .2), (4 if bar % 2 else 4.5, 92, .1)]: L.add(t + b * e, drum(f, .7, .25, 7, .12), g)
            for b in (2, 5) + ((1,) if p > 3 else ()): L.add(t + b * e, drum(210, .2, .1, 26, .8, 2600), .09)
            for b in (0, 2, 3, 5): L.add(t + b * e, jingle(), .05)
    return L.reverb(2.4, .28)


def usa():
    """D major with one Mixolydian turn. 4/4 at 80, clean electric guitar, wide horns, brushed snare."""
    q, L = .75, Loop(72)
    C = 'D3+A3+E4+F#4 D3+A3+E4+F#4 D3+G3+B3+D4 D3+A3+D4+F#4 B2+F#3+C#4+D4 G2+D3+A3+B3 A2+E3+B3+D4 A2+E3+A3+C#4 ' \
        'G2+D3+A3+B3 F#2+D3+A3+D4 E2+B2+G3+D4 A2+E3+G3+C#4 B2+F#3+A3+D4 F#2+C#3+A3+E4 G2+D3+A3+B3 A2+E3+B3+D4 ' \
        'D3+A3+E4+F#4 C3+G3+D4+E4 G2+D3+A3+B3 D3+A3+D4+F#4 B2+F#3+A3+D4 G2+D3+B3+D4 A2+E3+B3+D4 A2+E3+A3+C#4'
    H1 = 'B4/3 A4/1 | A4/2 F#4/2 | G4/1.5 F#4/.5 E4/2 | C#4/1 E4/3 | F#4/3 E4/1 | C#4/2 A3/2 | B3/1 D4/1 G4/2 | E4/4 | ' \
         'F#4/2 E4/1 D4/1 | E4/3 G4/1 | D4/2 B3/1 D4/1 | A3/4 | D4/1.5 E4/.5 F#4/2 | G4/2 B4/2 | A4/3 G4/1 | E4/4'
    lead(L, horn, H1, 32, q, .34, .5)
    lead(L, horn, 'D4/4 | D4/4 | B3/4 | A3/4 | A3/4 | A3/4 | B3/4 | B3/4 | A3/4 | G3/4 | G3/4 | F#3/4 | F#3/4 | G3/4 | D4/4 | C#4/4', 32, q, .14, .5)
    gtr = lambda f, d: pluck(round(f, 3), d, .22, .75, .8, (-2., 2.), .05)
    lead(L, gtr, 'F#5/3 E5/1 | A4/4 | B4/2 D5/2 | A4/4 | F#5/2 E5/1 D5/1 | B4/3 A4/1 | B4/2 E5/2 | C#5/4', 0, q, .30)
    chords(L, C, 0, 4, q, .045)
    for i, c in enumerate(C.split()):
        n = [freq(x) for x in c.split('+')]
        for s, k in enumerate([0, 1, 2, 3, 2, 1, 3, 2]):
            L.add((i * 4 + s / 2) * q + (.012 if s % 2 else 0), gtr(n[k], .7), .17 if s % 4 == 0 else .11)
        L.add(i * 4 * q, pluck(round(n[0] / 2, 3), 2.2, .3, .3, .9), .35)
        if i >= 4:
            L.add(i * 4 * q, drum(62, .7, .4, 7, .05), .26); L.add((i * 4 + 2.5) * q, drum(62, .7, .4, 8, .05), .16)
            for b in (1, 3): L.add((i * 4 + b) * q, shaker(.35, 1500, 7500, 12), .13)
            for b in range(8): L.add((i * 4 + b / 2) * q, shaker(.1, 5000), .035)
            if i % 8 == 7:
                for r in range(12): L.add((i * 4 + 2.5 + r / 8) * q, shaker(.12, 1200, 6500, 30), .03 + .007 * r)
    return L.reverb(2.8, .3)


def china():
    """Pentatonic on G, moving to D and back. 4/4 at 60, long-ringing zither with bends, bamboo flute, low drum, bowl."""
    q, L = 1., Loop(64)
    z = lambda f, d, b=0.: pluck(round(f, 3), d, .09, .85, .55, (0., 1.5), .12, b)
    C = 'E2+B2+D3 G2+D3+B3 D2+A2+E3 A2+E3+D4 G2+D3+B3 D2+A2+E3 E2+B2+G3 G2+D3+A3 D2+A2+F#3 B2+F#3+D4 G2+D3+B3 A2+E3+B3 E2+B2+G3 C2+G2+E3 D2+A2+E3 G2+D3+B3'.split()
    M = 'E4/1.5 D4/.5 B3/2 | D4/1 E4/1 G4/2 | A4/1 G4/.5 E4/.5 D4/2 | B3/1 D4/1 A3/2'
    Z = 'D5/1 B4/1 A4/2 | G4/1 A4/1 E4/2 | D4/1 E4/1 B3/1 A3/1 | G3/4'
    for start, m in ((0, M), (48, Z)):
        for b, f, d in tune(m)[0]:
            L.add(start + b, z(f, d, -2. if d >= 2 else 0.), .36)
            if d >= 2: L.add(start + b + 1, z(f * 2, .8), .09)
    lead(L, flute, 'B4/2 D5/1 B4/1 | A4/3 G4/1 | E4/1 G4/1 A4/1 D5/1 | B4/4 | F#5/2 E5/1 D5/1 | B4/2 A4/2 | B4/1 D5/1 E5/1 F#5/1 | E5/4', 16, q, .26)
    lead(L, flute, '-/4 | -/2 B4/2 | A4/4 | B4/4', 48, q, .12)
    chords(L, ' '.join(C), 0, 4, q, .045)
    for i, c in enumerate(C):
        n = [freq(x) for x in c.split('+')]
        n = n + [2 * n[0] * 2, 2 * n[1] * 2]
        for s, k in enumerate([0, 1, 2, 3, 4, 3, 2, 1]):
            if not (i < 4 and s % 2): L.add(i * 4 + s / 2, z(n[k], .8), .17 if s == 0 else .09)
        L.add(i * 4, drum(58, 1.4, .3, 4, .04, 700), .3)
        if i % 2: L.add(i * 4 + 2.5, drum(74, .9, .3, 6, .05, 900), .16); L.add(i * 4 + 3.5, drum(74, .9, .3, 6, .05, 900), .1)
        if i % 4 == 0: L.add(i * 4, bell(392 if i != 8 else 440, 5.5, (1, 2.71, 5.15), .55), .1)
        if i % 4 == 3:  # descending sweep across the strings
            for s, x in enumerate('E5 D5 B4 A4 G4 E4 D4 B3'.split()): L.add(i * 4 + 3 + s * .11, z(freq(x), .5), .05 + .006 * s)
    return L.reverb(3., .32)


def russia():
    """B minor with a flat-second colour, five-bar phrases, 4/4 at 75. Low wordless choir, button accordion, tremolo strings."""
    q, L = .8, Loop(64)
    C = ('B2+F#3+D4 B2+F#3+D4 E2+B2+G3+B3 F#2+C#3+A#3 B2+F#3+D4 G2+D3+B3 D2+A2+F#3+A3 E2+B2+G3+B3 C2+G2+E3+C4 F#2+C#3+A#3+C#4 '
         'B2+F#3+D4 G2+D3+B3 E2+B2+G3+B3 A2+E3+C#4 D2+A2+F#3+D4 G2+D3+B3 E2+B2+G3+B3 F#2+B2+D3+B3 F#2+C#3+A#3 B2+F#3+D4').split()
    P = ['F#4/3 G4/1 | F#4/2 D4/2 | E4/1 G4/1 B4/2 | A#4/3 C#5/1 | B4/4', 'B4/2 D5/2 | A4/3 F#4/1 | G4/2 B4/1 G4/1 | E4/2 G4/2 | F#4/4',
         'D5/3 C#5/1 | B4/2 G4/2 | E5/2 D5/1 B4/1 | C#5/3 A4/1 | D5/4', 'B4/2 G4/1 B4/1 | G4/2 E4/2 | D4/1 F#4/1 B4/2 | A#4/2 F#4/2 | B3/4']
    chords(L, ' '.join(C), 0, 4, q, .13, choir)
    for p, m in enumerate(P):
        if p != 2: lead(L, bayan, m, p * 20, q, .27)
        if p >= 2:
            for b, f, d in tune(m)[0]:  # tremolo strings carry phrase three and shadow phrase four
                n = int(d * 8)
                for s in range(n): L.add((p * 20 + b + s / 8) * q, pluck(round(f, 3), .12, .15, .8, 2.6, (0., 5.), .1), (.2 if p == 2 else .08) * (.7 + .3 * np.sin(np.pi * s / n)))
        if p == 2: lead(L, choir, m, p * 20, q, .16, .5)
    for i, c in enumerate(C):
        r = freq(c.split('+')[0])
        L.add(i * 4 * q, pluck(round(r, 3), 1.4, .25, .4, 1.), .34); L.add((i * 4 + 2) * q, pluck(round(r * 1.5, 3), 1., .25, .4, 1.2), .2)
        for b in (1, 3): 
            for x in c.split('+')[1:]: L.add((i * 4 + b) * q, pluck(round(freq(x), 3), .15, .2, .6, 3.), .09)
        L.add(i * 4 * q, drum(55, .9, .35, 6, .04, 700), .3); L.add((i * 4 + .5) * q, drum(55, .9, .35, 7, .03, 700), .14)
        if i % 5 == 0: L.add(i * 4 * q, bell(freq('B3'), 5, decay=.8), .13)
    return L.reverb(3., .3, 4000)


def israel():
    """E Dorian in 7/8 (3+2+2), modern and light. Oud-like low strings, clarinet, electric piano, goblet drum."""
    e, L = .25, Loop(70)
    a = 'B3/3 E4/2 D4/2 | B3/3 A3/2 B3/2 | D4/2 E4/1 F#4/2 E4/2 | B3/7'
    b = 'G4/3 F#4/2 E4/2 | D4/3 B3/4 | C#4/2 D4/1 E4/2 C#4/2 | B3/7'
    c = 'B4/5 A4/2 | G4/3 F#4/2 A4/2 | E4/7 | D4/3 F#4/4'
    d = 'G4/3 B4/2 D5/2 | C#5/5 A4/2 | B4/3 F#4/2 G4/2 | E4/7'
    H = {'a': 'E2+B3+D4+G4 G2+B3+D4+A4 D2+A3+D4+F#4 E2+B3+D4+F#4', 'b': 'E2+B3+D4+G4 B2+A3+D4+F#4 A2+A3+C#4+E4 B2+A3+D4+F#4',
         'c': 'G2+B3+D4+A4 E2+B3+D4+G4 A2+A3+C#4+G4 D2+A3+D4+F#4', 'd': 'E2+B3+D4+G4 A2+A3+C#4+E4 B2+A3+D4+F#4 E2+B3+D4+G4'}
    oud = lambda f, d: pluck(round(f, 3), d, .17, .7, 1.5, (-3., 3.), .2)
    for p, s in enumerate('ababcdcdab'):
        at = p * 28
        if s in 'ab': lead(L, oud, {'a': a, 'b': b}[s], at, e, .42)
        else: lead(L, clarinet, {'c': c, 'd': d}[s], at, e, .24)
        if p >= 8: lead(L, clarinet, {'a': 'E4/14 F#4/7 G4/7', 'b': 'E4/7 F#4/7 A4/7 F#4/7'}[s], at, e, .12)
        for i, ch in enumerate(H[s].split()):
            n, t = [freq(x) for x in ch.split('+')], (at + i * 7) * e
            for x in n[1:]:
                for b7, g in ((0, .1), (3, .055), (5, .055)): L.add(t + b7 * e, epiano(x, .5), g)
                L.add(t, pad(x, 7 * e), .02)
            for b7, m, g in ((0, 2, .3), (3, 3, .16), (5, 2, .2)): L.add(t + b7 * e, oud(n[0] * m / 2 if n[0] > 95 else n[0] * m / 1, .5), g)
            if p or i > 1:
                L.add(t, drum(88, .6, .5, 9, .1), .3)
                for b7, g in ((2, .06), (3, .12), (5, .12), (6, .05)): L.add(t + b7 * e, drum(330, .15, .15, 32, 1., 3000), g)
                L.add(t + 4 * e, drum(98, .5, .4, 11, .1), .14)
                for b7 in range(7): L.add(t + b7 * e, shaker(.09), .05 if b7 in (0, 3, 5) else .025)
    return L.reverb(1.8, .24)


def ukraine():
    """D Dorian with a raised fourth (G sharp), 3/4 at 80. Many-stringed lute-harp arpeggios, duct flute, low bowed strings."""
    q, L = .75, Loop(72)
    P = ['A4/2 G#4/.5 A4/.5 | F4/2 D4/1 | E4/1 G#4/1 B4/1 | A4/3', 'C5/2 B4/1 | A4/1 F4/1 G#4/1 | E4/1.5 F4/.5 E4/1 | D4/3',
         'F5/2 E5/1 | C5/2 A4/1 | B4/1 C5/1 D5/1 | A4/3', 'D5/1 C5/1 B4/1 | A4/2 F4/1 | G#4/1 A4/1 E4/1 | D4/3']
    H = ['D3+A3+F4 D3+A3+F4 E3+B3+G#4 A2+E3+C4', 'A2+E3+C4 D3+A3+F4 E3+B3+G#4 D3+A3+F4', 'F2+C3+A3 A2+E3+C4 E3+B3+D4 A2+E3+C4', 'D3+A3+F4 F2+C3+A3 E3+B3+G#4 D3+A3+F4']
    V = ['D3/6 | E3/3 | C3/3', 'E3/3 | F3/3 | G#3/3 | A3/3', 'A3/3 | C4/3 | B3/3 | E3/3', 'F3/3 | C3/3 | B2/3 | D3/3']
    ban = lambda f, d: pluck(round(f, 3), d, .1, 1., .7, (0., 2.), .08)
    for p in range(8):
        at, m, h = p * 12, P[p % 4], H[p % 4]
        if p in (4, 5): lead(L, bow, m, at, q, .4, .5)
        else: lead(L, pipe, m, at, q, .24)
        if p >= 2 and p not in (4, 5): lead(L, bow, V[p % 4], at, q, .3)
        if p in (4, 5): lead(L, ban, m, at, q, .16, 2)
        chords(L, h, at, 3, q, .04)
        for i, ch in enumerate(h.split()):
            n = [freq(x) for x in ch.split('+')]
            n += [n[0] * 4, n[1] * 2]
            for s, k in enumerate([0, 2, 4, 3, 2, 1] if p % 2 else [0, 1, 2, 4, 3, 2]):
                L.add((at + i * 3 + s / 2) * q + .004 * s, ban(n[k], .9), .26 if s == 0 else .15)
            if p >= 2:
                L.add((at + i * 3) * q, drum(70, .8, .3, 7, .07, 900), .24)
                for b in (1, 2): L.add((at + i * 3 + b) * q, drum(150, .25, .2, 20, .3, 1500), .07)
    return L.reverb(2.6, .3)


def lobby():
    """Neutral: suspended C minor, slow electronic pulse, distant bells."""
    L = Loop(64)
    C = 'C2+G2+Eb3+D4 Ab2+Eb3+C4+G4 F2+C3+Ab3+G4 G2+D3+C4+F4 C2+G2+Eb3+Bb3 Eb2+Bb2+G3+F4 Ab2+Eb3+C4+Bb4 Bb2+F3+D4+C5'.split()
    chords(L, ' '.join(C), 0, 8, 1, .11)
    for i, c in enumerate(C):
        n = [freq(x) for x in c.split('+')]
        for s in range(16):
            L.add(i * 8 + s / 2, pluck(round(n[0] * (2 if s % 8 in (3, 6) else 1), 3), .3, .3, .55, 2.2), .24 if s % 4 == 0 else .13)
            L.add(i * 8 + s / 2 + .25, shaker(.08, 5000), .025)
        for b in (0, 4): L.add(i * 8 + b, drum(52, 1., .4, 5, .03, 600), .3)
        for b in (2, 6): L.add(i * 8 + b, drum(180, .3, .1, 18, .5, 1800), .05)
    lead(L, lambda f, d: bell(f, d + 2.5, (1, 2, 3.01, 4.2), .9), 'G4/3 Eb5/5 | D5/3 C5/5 | Ab4/3 C5/5 | F4/3 G4/5 | Bb4/3 Eb5/5 | F5/3 D5/5 | C5/3 G4/5 | F4/3 D5/5', 0, 1, .16)
    return L.reverb(3.4, .4)


def _sting(d, f):
    L = Loop(d + 4)
    f(L)
    x = L.reverb(2., .3).x[:int(d * SR)]
    return x * np.minimum(1, (d - T(d)) / 1.2)


def victory():
    def f(L):
        lead(L, horn, 'D4/1 A4/1 G4/.5 A4/.5 B4/1 F#5/4', 0, .42, .4, .5); lead(L, horn, 'A3/1 D4/1 D4/1 G4/1 D5/4', 0, .42, .28, .5)
        chords(L, 'D3+A3+F#4 G2+D3+B3 D3+A3+E4+F#4+A4 D3+A3+E4+F#4+A4', 0, 2, .42, .08)
        for b, g in ((0, .4), (2, .4), (3, .2), (3.5, .25), (4, .6)): L.add(b * .42, drum(60, 1.2, .5, 5, .2), g)
        L.add(4 * .42, shaker(2.5, 3000, 10000, 1.6), .2)
    return _sting(5., f)


def defeat():
    def f(L):
        lead(L, bow, 'G3/1.5 F3/.5 Eb3/2 D3/1 C3/4', 0, .5, .5); lead(L, choir, 'C3/2 Ab2/2 G2/1 C2/4', 0, .5, .4)
        chords(L, 'C2+G2+Eb3 Ab2+Eb3+C4 C2+G2+C3 C2+G2+C3', 0, 2, .5, .1)
        for b, g in ((0, .4), (2, .35), (5, .6)): L.add(b * .5, drum(48, 1.8, .4, 3, .06, 500), g)
        L.add(2.5, bell(130.8, 4, decay=.8), .2)
    return _sting(5.5, f)


LOOPS = dict(iran=iran, usa=usa, china=china, russia=russia, israel=israel, ukraine=ukraine, lobby=lobby)
STINGS = dict(victory=victory, defeat=defeat)
