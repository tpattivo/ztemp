pass
2027-01-01 — `audio_vintage_mix.wav`: −14.6 LUFS integrated, −1.8 dBTP (ffmpeg loudnorm measurement); `foley.wav`,
`base_main.wav` present; `music.wav` regenerated from `_tools/music.py` (279.61 s, peak 0.986, numpy-only path).
Note: `mix.wav` and `voice.wav` are not retained on disk (git-ignored intermediates); regenerate via 01_script →
`_tools/tts.py`, then 02_audio step 2 with `mix_master.py` (always `--voice-offset 0`).
