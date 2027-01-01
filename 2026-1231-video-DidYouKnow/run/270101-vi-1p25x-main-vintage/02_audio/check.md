pass
2027-01-01 — `mix.wav` (natural clock, 277.4 s): −14.1 LUFS integrated, −1.5 dBTP; `audio_vintage_mix.wav`
(final clock, 221.9 s + tail): −14.7 LUFS integrated, −1.2 dBTP (ffmpeg loudnorm measurement). `music.wav`
regenerated from `_tools/music.py` for the 277.4 s timeline; `foley.wav` from `_tools/foley_vintage.py` at
speed 1.25 (222.5 s buffer); `base_main.wav` from `mix.wav` sped by 1.25 (to be re-extracted from the final
main master at delivery per contract). Mix levels from run.json (`bgm_gain` 0.62, `duck_db` −6.5,
`--voice-offset 0`). Note: scipy was installed into the default Python 3.13 so the vendored
`mix_master.py` (needs `signal`/`uniform_filter1d`) runs.
