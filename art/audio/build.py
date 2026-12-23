"""python build.py OUT REPORT [filter]: synthesise, master, encode, then measure the decoded mp3 files."""
import difflib, json, re, subprocess, sys
from pathlib import Path
import numpy as np
import pyloudnorm
import music, sfx, voices
from synth import SR, Loop

OUT, REP = Path(sys.argv[1]), Path(sys.argv[2])
only = re.compile(sys.argv[3] if len(sys.argv) > 3 else '.')
LEAD, CEIL = .25, 10 ** (-2 / 20)
AUDIO_JS = (Path(__file__).parents[2] / 'src/audio.js').read_text()
METER = pyloudnorm.Meter(SR)
# loudest 400 ms, K weighted. Music and voices use integrated loudness instead.
TARGET = {'rifle': -21, 'hmg': -17, 'cannon': -15, 'artillery': -16, 'rocket': -18, 'aa': -17, 'jet': -18, 'drone': -25, 'engine': -24,
          'explosion-small': -16, 'explosion-large': -13, 'build': -20, 'collapse': -16, 'alarm': -19, 'superweapon': -12,
          'tap': -32, 'ready': -23, 'tick': -28, 'start': -17, 'error': -24, 'cash': -25, 'victory': -17, 'defeat': -17}


def kweight(x):
    for f in METER._filters.values(): x = f.apply_filter(x)
    return x


def loud(x, integrated):
    if integrated: return METER.integrated_loudness(x)
    x = np.pad(x, (0, max(0, int(.4 * SR) - len(x))))
    c = np.concatenate([[0], np.cumsum(kweight(x) ** 2)]); w = int(.4 * SR)
    return -.691 + 10 * np.log10((c[w:] - c[:-w]).max() / w + 1e-12)


def encode(x, path, sr, kbps):
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', '-map_metadata', '-1', '-ar', str(sr), '-b:a', f'{kbps}k', str(path)],
                   input=x.astype('<f4').tobytes(), check=True)


def decode(path):
    return np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', str(path), '-ar', str(SR), '-ac', '1', '-f', 'f32le', '-'], capture_output=True, check=True).stdout, '<f4').astype(float)


def soft(x, knee=.6):
    a = np.abs(x); return np.where(a > knee, np.sign(x) * (knee + (CEIL - knee) * np.tanh((a - knee) / (CEIL - knee))), x)


def master(name, x, target, integrated, loop, sr, kbps):
    x = x - (x.mean() if loop else 0)
    trim = 0.
    for _ in range(4):
        y = x
        for _ in range(4): y = y * 10 ** ((target - loud(y, integrated)) / 20); y = soft(y)  # converge through the soft knee
        y = y * 10 ** (trim / 20)
        if loop: n = int(LEAD * SR); y = np.concatenate([y[-n:], y, y[:n]])
        encode(y, OUT / f'{name}.mp3', sr, kbps)
        peak = 20 * np.log10(np.abs(decode(OUT / f'{name}.mp3')).max())
        if peak <= -1: break
        trim -= peak + 1.1


def measure(name, integrated):
    x = decode(OUT / f'{name}.mp3'); n = len(x)
    p = np.abs(np.fft.rfft(x * np.hanning(n) if n > SR * 5 else x)) ** 2; f = np.fft.rfftfreq(n, 1 / SR); tot = p.sum()
    w = int(.02 * SR); e = np.sqrt(np.convolve(x ** 2, np.ones(w) / w, 'same')); pk = e.argmax(); below = np.flatnonzero(e[pk:] < e[pk] / 10)
    q = int(.5 * SR); r = np.array([np.sqrt((x[i:i + q] ** 2).mean()) for i in range(0, max(1, n - q), q)])
    return dict(kb=round((OUT / f'{name}.mp3').stat().st_size / 1000, 1), s=round(n / SR, 2), peak=round(20 * np.log10(np.abs(x).max() + 1e-9), 1),
                loud=round(loud(x, integrated), 1), centroid=round((f * p).sum() / tot), low=round(p[f < 150].sum() / tot, 2), mid=round(p[(f >= 150) & (f < 500)].sum() / tot, 2),
                high=round(p[f > 2000].sum() / tot, 2), t20=round(below[0] / SR if len(below) else n / SR, 3), rise=round(pk / SR, 3),
                quietest=round(20 * np.log10(r.min() / (np.sqrt((x ** 2).mean()) + 1e-9) + 1e-9), 1))


def pitch(name):
    """Median autocorrelation pitch of a voice line"""
    x = decode(OUT / f'{name}.mp3'); w, out = int(.05 * SR), []
    for i in range(0, len(x) - w, w // 2):
        y = np.abs(x[i:i + w]); y = y - y.mean(); c = np.correlate(y, y, 'full')[w - 1:]; a, b = SR // 330, SR // 70; k = a + c[a:b].argmax()
        if c[k] > .4 * c[0] and c[0] > 1: out.append(SR / k)
    return round(float(np.median(out))) if out else 0


def chroma(x, bar):
    n = int(bar * SR); f = np.fft.rfftfreq(n, 1 / SR); ok = (f > 60) & (f < 2000); pc = np.round(12 * np.log2(f[ok] / 440)).astype(int) % 12
    out = []
    for i in range(0, len(x) - n + 1, n):
        c = np.bincount(pc, np.abs(np.fft.rfft(x[i:i + n] * np.hanning(n)))[ok], 12); out.append(c / np.linalg.norm(c))
    return np.array(out)


def pictures(rows):
    import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
    def sheet(names, path, cols, top):
        rws = -(-len(names) // cols); fig, ax = plt.subplots(rws * 2, cols, figsize=(cols * 3.6, rws * 3.4), squeeze=False, gridspec_kw=dict(height_ratios=[1, 2.4] * rws))
        for a in ax.flat: a.axis('off')
        for i, n in enumerate(names):
            x = decode(OUT / f'{n}.mp3'); a, b = ax[i // cols * 2, i % cols], ax[i // cols * 2 + 1, i % cols]
            a.axis('on'); b.axis('on'); a.plot(np.arange(len(x)) / SR, x, lw=.4); a.set_ylim(-1, 1); a.set_xlim(0, len(x) / SR); a.set_title(n, fontsize=9); a.tick_params(labelsize=6)
            nf = 4096 if len(x) > SR * 9 else 512
            b.specgram(np.pad(x, nf) + 1e-7, nf, SR, noverlap=nf * 3 // 4 if nf == 512 else 0, vmin=-140, vmax=-30, cmap='magma'); b.set_yscale('log'); b.set_ylim(40, top); b.tick_params(labelsize=6)
        plt.tight_layout(); plt.savefig(path, dpi=80); plt.close()
    fx = [n for n in rows if not re.match('music|voice', n)]
    for i in range(0, len(fx), 12): sheet(fx[i:i + 12], REP / f'fx{i // 12}.png', 4, 16000)
    mu = [n for n in rows if n.startswith('music')]
    if mu:
        sheet(mu, REP / 'music.png', 2, 8000)
        fig, ax = plt.subplots(len(mu), 1, figsize=(11, 1.9 * len(mu)), squeeze=False)
        for a, n in zip(ax[:, 0], mu):
            a.imshow(chroma(decode(OUT / f'{n}.mp3')[int(LEAD * SR):], BAR[n[6:]]).T, aspect='auto', origin='lower', cmap='magma'); a.set_title(n + ' chroma per bar', fontsize=8); a.set_yticks(range(12), 'A A# B C C# D D# E F F# G G#'.split(), fontsize=6)
        plt.tight_layout(); plt.savefig(REP / 'chroma.png', dpi=80); plt.close()
    vo = [n for n in rows if re.match('voice.*(select-1|alert)', n)]
    if vo: sheet(vo, REP / 'voices.png', 4, 8000)


BAR = dict(iran=2, usa=3, china=4, russia=3.2, israel=1.75, ukraine=2.25, lobby=4)


def main():
    OUT.mkdir(parents=True, exist_ok=True); REP.mkdir(parents=True, exist_ok=True)
    rows, bad, texts = {}, [], {}
    js = {k.strip("'"): float(v) for k, v in re.findall(r"('?[\w-]+'?): (\d+)", re.search(r'LOOPS = \{.*?\n(.*?)\};', AUDIO_JS, re.S)[1])}
    def job(name, make, target, integrated=False, loop=False, sr=44100, kbps=64):
        if not only.search(name): return
        x = make()
        if loop and js.get(name) != len(x) / SR: bad.append(f'{name}: loop length differs from audio.js')
        master(name, x, target, integrated, loop, sr, kbps); rows[name] = measure(name, integrated); print(name, rows[name], flush=True)
    for a, f in music.LOOPS.items(): job(f'music-{a}', f, -20, True, True, 32000, 64)
    for a, f in music.STINGS.items(): job(a, f, TARGET[a])
    for n, f in sfx.LOOPS.items(): job(n, f, TARGET[n], loop=True)
    for n, f in sfx.ONE.items(): job(n, f, TARGET[re.sub(r'-\d$', '', n)])
    if only.search('voice-'):
        for n, (x, text, lang) in voices.make().items(): job(n, lambda: x, -17, True, sr=24000, kbps=48); texts[n] = (text, lang)

    # ---------- checks ----------
    def need(ok, msg):
        if not ok: bad.append(msg)
    for n, r in rows.items():
        need(re.fullmatch(r'[A-Za-z0-9-]+', n), f'{n}: file name')
        need(r['peak'] <= -.9, f'{n}: peak {r["peak"]}'); need(r['peak'] > -26, f'{n}: too quiet')
        want = -20 if n.startswith('music') else -17 if n.startswith('voice') else TARGET[re.sub(r'-\d$', '', n)]
        need(abs(r['loud'] - want) < 1.5, f'{n}: loudness {r["loud"]} wanted {want}')
        if n.startswith('music'): need(r['kb'] <= 600, f'{n}: size'); need(r['quietest'] > -20, f'{n}: silent gap')
        if n.startswith('rifle'): need(r['centroid'] > 1300 and r['t20'] < .12, f'{n}: not a crack')
        if n.startswith('cannon'): need(r['low'] > .3 and r['mid'] > .08 and .1 < r['t20'] < 1.2, f'{n}: no thump')
    for a, bar in BAR.items():
        if f'music-{a}' in rows:
            c = chroma(decode(OUT / f'music-{a}.mp3')[int(LEAD * SR):], bar); step = 1 - (c[1:] * c[:-1]).sum(1)
            rows[f'music-{a}']['bars_changing'] = round(float((step > .1).mean()), 2); need((step > .1).mean() > .35, f'{a}: static harmony')
    total = sum(p.stat().st_size for p in OUT.glob('*.mp3')) / 1e6
    print('total MB', round(total, 2)); need(total <= 6, 'total size')
    pictures(rows)
    if texts:
        print('pitch Hz', {a: [pitch(n) for n in texts if a in n and '-1' in n] for a in voices.CAST})
        from faster_whisper import WhisperModel
        asr = WhisperModel('small', compute_type='int8'); wd = lambda s: re.findall(r'\w+', s.lower().replace("'", ''))
        for n, (text, lang) in texts.items():
            got = ' '.join(s.text for s in asr.transcribe(str(OUT / f'{n}.mp3'), beam_size=5, language=lang)[0]); a, b = wd(text), wd(got)
            hit = sum(w in b for w in a) / len(a) if lang == 'en' else difflib.SequenceMatcher(None, ''.join(a), ''.join(b)).ratio(); rows[n]['asr'] = round(hit, 2); print(f'{hit:.2f} {n}: {text} => {got}')
            need(hit >= (.6 if 'usa' in n else .4), f'{n}: heard "{got}" for "{text}"')
    json.dump(rows, open(REP / 'measurements.json', 'w'), indent=0)
    print('\n'.join(['PROBLEMS'] + bad if bad else ['all checks passed']))
    sys.exit(bool(bad))


main()
