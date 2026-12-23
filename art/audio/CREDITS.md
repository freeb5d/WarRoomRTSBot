# Audio credits and licences

Music and effects are synthesised by `music.py` and `sfx.py`. No recordings, sample packs or existing melodies are used.

Radio voices were rendered with Piper on GitHub Actions and then pitch shifted and filtered. Neither Piper nor any voice model is shipped with the game.

| Part | Used for | Licence of the recordings | Training chain | Source |
|---|---|---|---|---|
| Piper 1.9.2 (engine) | build tool only | GPL-3.0-or-later | | https://github.com/OHF-Voice/piper1-gpl |
| amir (medium) | iran | CC0 | see model card | https://datacula.com/tts-databases |
| joe (medium) | usa | CC0 | rdh (CC0) | https://github.com/OHF-Voice/voice-datasets |
| chaowen (medium) | china, Mandarin lines | CC0 | see model card | https://github.com/OHF-Voice/voice-datasets |
| l2arctic (medium), speaker TXHC | china, English lines | CC BY-NC 4.0, non-commercial only | hifi_tts_92 | L2-ARCTIC, Zhao et al., Interspeech 2018 |
| dmitri (medium) | russia | CC0 | see model card | https://github.com/OHF-Voice/voice-datasets |
| saspeech (medium) | israel | see https://www.openslr.org/134, non-commercial only | see model card | SASPEECH, Sharoni et al. |
| mykyta (high) | ukraine | Apache 2.0 | see model card | https://github.com/egorsmkv/ukrainian-tts-datasets |

The china and israel voices must be replaced before the game is ever sold or carries paid items.

Model cards: https://huggingface.co/rhasspy/piper-voices/tree/97f2183611472245675bc257b5849a85ad0e853e (pinned revision).
Piper's own review of voices whose whole chain permits commercial use: https://github.com/OHF-Voice/piper1-gpl/blob/main/docs/COMMERCIAL_USE.md

Credit is required for l2arctic and SASPEECH, as listed above.
