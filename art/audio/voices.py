"""Radio lines through Piper (offline TTS). Voice models and licences: see CREDITS.md. Runs on CI only; models are never shipped."""
import tempfile, wave
from pathlib import Path
from urllib.request import urlretrieve
import numpy as np
from scipy import signal
from synth import SR, T, filt, noise, norm

REV = '97f2183611472245675bc257b5849a85ad0e853e'  # voices get retrained under the same name, so pin what was reviewed
URL = f'https://huggingface.co/rhasspy/piper-voices/resolve/{REV}/en/en_US'
# army: voice, quality, pitch, pace, radio band, drive, hiss, squelch tone
CAST = {
    'iran':    ('norman', 'medium', .95, 1.00, (320, 3300), 1.6, .010, 1100),
    'usa':     ('joe', 'medium', 1.0, .92, (380, 3600), 2.2, .014, 1450),
    'china':   ('ljspeech', 'high', .97, .96, (300, 3900), 1.4, .006, 1750),
    'russia':  ('john', 'medium', .86, 1.02, (260, 2900), 2.8, .018, 820),
    'israel':  ('kristin', 'medium', 1.06, .90, (420, 3700), 1.8, .008, 2050),
    'ukraine': ('mike', 'medium', 1.05, .95, (340, 3200), 2.0, .016, 1280),
}
LINES = {
    'iran': dict(select=['Watching the ridge line.', 'We are listening, commander.', 'Patient and prepared.'],
                 move=['Taking the high road.', 'Crossing the valley now.', 'We will hold that ground.'],
                 attack=['Target is in our sights.', 'Strike once, and strike well.', 'Break their front line.'], alert=['Our base is under attack!']),
    'usa': dict(select=['Go ahead, command.', 'Team is up and ready.', 'What do you need, boss?'],
                move=['Rolling out now.', 'Copy, changing position.', 'On our way, stay sharp.'],
                attack=['Weapons free, light them up.', 'Putting rounds on target.', 'Hit them hard and keep moving.'], alert=['Heads up, our base is under attack!']),
    'china': dict(select=['Unit standing in formation.', 'Your plan, commander?', 'All systems are in order.'],
                  move=['Advancing in good order.', 'New position confirmed.', 'Moving together, step by step.'],
                  attack=['Concentrate fire on that target.', 'Begin the assault.', 'Leave them no way out.'], alert=['Warning. Our base is under attack.']),
    'russia': dict(select=['Engine is warm. Speak.', 'We are here, commander.', 'Heavy armor, ready.'],
                   move=['Slow and steady, we go.', 'The road is ours.', 'Moving through, make way.'],
                   attack=['Load the gun and fire.', 'Crush that position.', 'They will feel this one.'], alert=['The enemy is hitting our base!']),
    'israel': dict(select=['Eyes open, channel clear.', 'Ready when you are.', 'I have the map. Where to?'],
                   move=['Quick and quiet, moving.', 'Taking the short way in.', 'Route is clear, going now.'],
                   attack=['Target locked, engaging.', 'One clean hit coming up.', 'Closing in on them fast.'], alert=['Alert! Our base is under attack!']),
    'ukraine': dict(select=['We are with you, commander.', 'Crew is ready to work.', 'Standing firm. Give the word.'],
                    move=['Across the fields we go.', 'Shifting to the new line.', 'Keep close, we are moving.'],
                    attack=['Send it, straight on target.', 'Push them back, everyone.', 'No step back. Open fire.'], alert=['They are attacking our base!']),
}


def radio(x, band, drive, hiss, beep):
    env = np.sqrt(filt(x ** 2, None, 12, 1).clip(1e-9))
    x = x / (env + .12 * env.max())  # levelling, as a radio does
    x = np.tanh(drive * norm(filt(x, *band, order=4)))
    x = filt(x, band[0], band[1] + 400, 4)
    x = .8 * norm(x)
    def click(d, f): return (.35 * filt(noise(d), 900, 4200) + .1 * np.sin(2 * np.pi * f * T(d))) * np.minimum(1, (d - T(d)) / .015) * .35
    a, b = click(.05, beep), click(.09, beep * .8)
    body = np.concatenate([a, x, b])
    bed = filt(noise(len(body) / SR + .01)[:len(body)], *band) * hiss
    y = body + bed
    y[-400:] *= np.linspace(1, 0, 400)
    return y


def make():
    """-> {file name: (samples, text)}"""
    from piper import PiperVoice, SynthesisConfig
    out, tmp = {}, Path(tempfile.mkdtemp())
    for army, (name, q, pitch, pace, *fx) in CAST.items():
        base = f'en_US-{name}-{q}.onnx'
        for f in (base, base + '.json'): urlretrieve(f'{URL}/{name}/{q}/{f}', tmp / f)
        v = PiperVoice.load(str(tmp / base))
        for kind, lines in LINES[army].items():
            for i, text in enumerate(lines, 1):
                with wave.open(str(tmp / 'o.wav'), 'wb') as w:
                    v.synthesize_wav(text, w, syn_config=SynthesisConfig(length_scale=pace * pitch, noise_scale=.45, noise_w_scale=.4))
                with wave.open(str(tmp / 'o.wav')) as w:
                    sr, x = w.getframerate(), np.frombuffer(w.readframes(w.getnframes()), np.int16) / 32768
                x = signal.resample(x, int(len(x) * SR / sr / pitch))  # small pitch and size shift makes a new character
                loud = np.flatnonzero(np.abs(x) > .02 * np.abs(x).max())
                x = np.pad(x[max(0, loud[0] - 600):loud[-1] + 2500], (0, 200))
                out[f'voice-{army}-{kind}-{i}'] = (radio(x, *fx), text)
    return out
