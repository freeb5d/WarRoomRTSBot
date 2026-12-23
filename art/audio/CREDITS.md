# Audio credits and licences

Music and effects are synthesised by `music.py` and `sfx.py`. No recordings, sample packs or existing melodies are used.

Radio voices were rendered with Piper on GitHub Actions and then pitch shifted and filtered. Neither Piper nor any voice model is shipped with the game.

| Part | Used for | Licence of the recordings | Training chain | Source |
|---|---|---|---|---|
| Piper 1.9.2 (engine) | build tool only | GPL-3.0-or-later | | https://github.com/OHF-Voice/piper1-gpl |
| norman (medium) | iran | public domain (LibriVox) | from scratch | https://brycebeattie.com/files/tts/ |
| joe (medium) | usa | CC0 | rdh (CC0) | https://github.com/OHF-Voice/voice-datasets |
| ljspeech (high) | china | public domain (LibriVox) | from scratch | https://keithito.com/LJ-Speech-Dataset/ |
| john (medium) | russia | public domain (LibriVox) | kristin | https://brycebeattie.com/files/tts/ |
| kristin (medium) | israel | public domain (LibriVox) | from scratch | https://brycebeattie.com/files/tts/ |
| mike (medium) | ukraine | CC0 | rdh (CC0) | https://github.com/OHF-Voice/voice-datasets |
| rdh (base of joe, mike) | not used directly | CC0 | from scratch | https://github.com/r-dh/dutch-vl-tts |

Model cards: https://huggingface.co/rhasspy/piper-voices/tree/97f2183611472245675bc257b5849a85ad0e853e/en/en_US (pinned revision).
Piper's own review of voices whose whole chain permits commercial use: https://github.com/OHF-Voice/piper1-gpl/blob/main/docs/COMMERCIAL_USE.md

No credit is legally required. The Nabu Casa dataset asks politely to be cited, for example:
"Radio voices made with Piper, using public domain LibriVox recordings and the CC0 Nabu Casa Voice Datasets."
