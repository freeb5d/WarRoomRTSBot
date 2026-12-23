"""Radio lines through Piper (offline TTS). Voice models and licences: see CREDITS.md. Runs on CI only; models are never shipped."""
import re, tempfile
from pathlib import Path
from urllib.request import urlretrieve
import numpy as np
from scipy import signal
from synth import SR, T, filt, noise, norm

REV = '97f2183611472245675bc257b5849a85ad0e853e'  # voices get retrained under the same name, so pin what was reviewed
URL = f'https://huggingface.co/rhasspy/piper-voices/resolve/{REV}'
# army: voice, speaker, pitch, pace, radio band, drive, hiss, squelch tone
CAST = {
    'iran':    ('fa/fa_IR/amir/medium', None, .95, 1.00, (300, 3600), 1.5, .010, 1100),
    'usa':     ('en/en_US/joe/medium', None, 1.0, .92, (380, 3600), 2.2, .014, 1450),
    'china':   ('zh/zh_CN/chaowen/medium', None, .98, .96, (300, 3900), 1.4, .006, 1750),
    'russia':  ('ru/ru_RU/dmitri/medium', None, .90, 1.02, (260, 3200), 2.2, .016, 820),
    'israel':  ('he/he_IL/saspeech/medium', None, 1.0, .95, (360, 3700), 1.6, .008, 2050),
    'ukraine': ('uk/uk_UA/mykyta/high', None, 1.0, .97, (330, 3500), 1.7, .014, 1280),
}
# Chinese speech has too few English sounds in its voice model, so those lines use recorded Mandarin speakers of English.
CHINA_EN = ('en/en_US/l2arctic/medium', 'TXHC')
# The first select, move and attack line is in the army's own language, the rest is English with its accent.
LINES = {
    'iran': dict(select=['بله قربان، گوش به فرمانیم.', 'We are listening, commander.', 'Ready for your order, sir.'],
                 move=['چشم قربان، راه افتادیم.', 'We are moving, sir.', 'Going to the new position.'],
                 attack=['آتش! حمله کنید!', 'Fire on the target!', 'Attack! Do not stop!'], alert=['Commander! They attack our base!']),
    'usa': dict(select=['Go ahead, command.', 'Team is up and ready.', 'What do you need, boss?'],
                move=['Rolling out now.', 'Copy, changing position.', 'On our way, stay sharp.'],
                attack=['Weapons free, light them up.', 'Putting rounds on target.', 'Hit them hard and keep moving.'], alert=['Heads up, our base is under attack!']),
    'china': dict(select=['指挥官，请指示。', 'Your order, commander?', 'We are ready.'],
                  move=['收到，正在前进。', 'Moving to the new position.', 'We go together.'],
                  attack=['目标锁定，开火！', 'Fire on the target!', 'Begin the attack.'], alert=['Warning! Our base is under attack!']),
    'russia': dict(select=['Слушаю, командир.', 'We are here, commander.', 'Tank is ready. Speak.'],
                   move=['Есть, выдвигаемся.', 'We are moving, commander.', 'The road is ours.'],
                   attack=['Огонь по цели!', 'Fire on the target!', 'Destroy that position.'], alert=['Commander! The enemy is in our base!']),
    'israel': dict(select=['כן, המפקד.', 'Ready, commander.', 'What is the plan?'],
                   move=['קיבלתי, אנחנו זזים.', 'We are on the way.', 'Moving quick and quiet.'],
                   attack=['אש על המטרה!', 'Fire on the target!', 'We attack now.'], alert=['Commander! Our base is under attack!']),
    'ukraine': dict(select=['Слухаю, командире.', 'We are with you, commander.', 'The team is ready.'],
                    move=['Прийнято, рушаємо.', 'We are moving, commander.', 'Going to the new line.'],
                    attack=['Вогонь по цілі!', 'Fire on the target!', 'Push them back!'], alert=['Commander! They attack our base!']),
}
LANG = dict(iran='fa', usa='en', china='zh', russia='ru', israel='he', ukraine='uk')
language = lambda army, kind, i: LANG[army] if army == 'usa' or (kind != 'alert' and i == 1) else 'en'

# ---- accent: English spoken only with the sounds the native voice was trained on
SAMPLE = {
    'fa': 'سلام فرمانده، ژنرال گفت چرا خانه پنجره ندارد؟ قطار ظهر از شهر بزرگ به کوه می‌رود و ما آب و غذا آوردیم.',
    'ru': 'Съешь же ещё этих мягких французских булок, да выпей чаю. Широкая электрификация южных губерний даст мощный толчок подъёму сельского хозяйства.',
    'uk': 'Чуєш їх, доцю, га? Кумедна ж ти, прощайся без ґольфів! Жебракують філософи при ґанку церкви в Гадячі, ще й шатро їхнє п’яне знаємо.',
    'he': 'שלום המפקד, איך אפשר לדעת מה קורה בצפון? דג סקרן שט בים מאוכזב ולפתע מצא חברה.',
}
NEAR = { # English sound: what a learner says instead, best first; the first one the language has is used
    'ɹ': 'rɾʁ', 'ɾ': 'td', 'θ': 'st', 'ð': 'zd', 'w': 'vʋu', 'v': 'vʋ', 'æ': 'ɛæea', 'ɛ': 'ɛe', 'e': 'eɛ', 'ɪ': 'iɪ', 'i': 'i', 'ᵻ': 'i', 'ʊ': 'uʊ', 'u': 'u', 'ʌ': 'aɑɐ', 'ɐ': 'aɑɐ', 'ə': 'eɛa',
    'ɑ': 'ɑaɐ', 'a': 'aɑɐ', 'ɔ': 'oɔ', 'o': 'oɔ', 'ɒ': 'oɔɑ', 'ŋ': 'nŋ', 'h': 'hxɦχ', 'ɡ': 'ɡg', 'ʃ': 'ʃʂɕ', 'ʒ': 'ʒʐ', 'l': 'lɫ', 'ɫ': 'lɫ', 'j': 'j', 'x': 'xχ', 'ʔ': 't',
}
DEVOICE = dict(zip('bdɡzvʒ', 'ptksfʃ'))


def accent(voice, lang, text):
    """Phonemes of an English sentence, pronounced the way a speaker of lang would."""
    from piper.phonemize_espeak import EspeakPhonemizer
    own = {p for s in voice.phonemize(SAMPLE[lang]) for p in s}
    out = []
    for sentence in EspeakPhonemizer().phonemize('en-us', text):
        s = ''.join(sentence).replace('ɚ', 'əɹ').replace('ɜː', 'əɹ').replace('ɝ', 'əɹ')
        if lang == 'fa': s = re.sub(r'(^| )([ˈˌ]?)s(?=[ptkmnlw])', r'\1es\2', s)  # no word starts with two consonants
        if lang in ('ru', 'uk'): s = s.replace('ː', '')
        if lang == 'ru': s = re.sub(r'[bdɡzvʒ](?=[ .,!?]|$)', lambda m: DEVOICE[m[0]], s)
        for c in s:
            pick = next((n for n in NEAR.get(c, c) if n in own), None)
            if c in ' .,!?ˈˌː': pick = c if c in voice.config.phoneme_id_map else None
            elif pick is None: pick = next((n for n in NEAR.get(c, c) if n in voice.config.phoneme_id_map), None); print('  untrained sound', lang, c, pick)
            if pick: out.append(pick)
    return out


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
    """-> {file name: (samples, text, language)}"""
    from piper import PiperVoice, SynthesisConfig
    out, tmp = {}, Path(tempfile.mkdtemp())
    def voice(path):
        lang, region, name, q = path.split('/'); base = f'{region}-{name}-{q}.onnx'
        for f in (base, base + '.json'): urlretrieve(f'{URL}/{path}/{f}', tmp / f)
        return PiperVoice.load(str(tmp / base))
    for army, (path, speaker, pitch, pace, *fx) in CAST.items():
        own = voice(path); foreign = voice(CHINA_EN[0]) if army == 'china' else None
        for kind, lines in LINES[army].items():
            for i, text in enumerate(lines, 1):
                lang, v = language(army, kind, i), own
                cfg = SynthesisConfig(length_scale=pace * pitch, noise_scale=.5, noise_w_scale=.5)
                if lang == 'en' and foreign: v = foreign; cfg.speaker_id = v.config.speaker_id_map[CHINA_EN[1]]
                if lang == 'en' and army not in ('usa', 'china'):
                    ph = accent(v, LANG[army], text); print(army, text, '->', ''.join(ph)); x = v.phoneme_ids_to_audio(v.phonemes_to_ids(ph), cfg); x = x[0] if isinstance(x, tuple) else x; x = x / np.abs(x).max()
                else: x = np.concatenate([c.audio_float_array for c in v.synthesize(text, cfg)])
                sr = v.config.sample_rate
                x = signal.resample(x, int(len(x) * SR / sr / pitch))  # small pitch and size shift makes a new character
                loud = np.flatnonzero(np.abs(x) > .02 * np.abs(x).max())
                x = np.pad(x[max(0, loud[0] - 600):loud[-1] + 2500], (0, 200))
                out[f'voice-{army}-{kind}-{i}'] = (radio(x, *fx), text, lang)
    return out
