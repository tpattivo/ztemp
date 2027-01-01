# 02_audio — score, foley and mixes

One job: turn the timeline, voice, cues and foley into a finished audio master for each cut.

## Inputs

- Working (this run): `../01_script/output/timeline.json`, `../01_script/output/voice.wav`,
  `../01_script/output/events.json`
- Working (this run, vintage reuse): `../../out/ban-co-biet-2026-vi.mp4` (existing main 1.5× master, audio extracted
  to `base_main.wav`; if absent, build the main cut first and extract from `output/mix.wav` sped 1.5×)
- Reference (every run): `../../_shared/video-rules.md` (§ Music & sound), `../../_shared/tooling.md`
  (ffmpeg path, mix_master patches), `../../_shared/sources.md` (not needed unless cues report facts)

Do NOT load: cut render pages, `references/source/` of 01, other `_shared/` files.

## Process

1. Main score: `python _tools/music.py` → `output/music.wav` (120 BPM, reads the timeline for section energy).
2. Main mix on the natural clock (always `--voice-offset 0`; keep the local `mix_master.py` patches `--bgm-file`
   and `--duck-db`):

   ```bash
   D=$(python -c "import json;print(json.load(open('stages/01_script/output/timeline.json'))['duration'])")
   python tools/explainer-video/core/audio/mix_master.py --duration $D --bgm none \
     --bgm-file stages/02_audio/output/music.wav --bgm-gain 0.62 --duck-db -6.5 \
     --voice stages/01_script/output/voice.wav --voice-offset 0 \
     --events-json stages/01_script/output/events.json --out stages/02_audio/output/mix.wav
   ```

3. Vintage foley (on the 1.5× clock, lines up with `base_main.wav`): `python _tools/foley_vintage.py` →
   `output/foley.wav`.
4. Extract the main 1.5× master for vintage reuse (ffmpeg path: see `../../_shared/tooling.md`):

   ```bash
   ffmpeg -y -i out/ban-co-biet-2026-vi.mp4 -vn -ac 2 -ar 48000 stages/02_audio/output/base_main.wav
   ```

5. Vintage audio mix:

   ```bash
   ffmpeg -y -i stages/02_audio/output/base_main.wav -i stages/02_audio/output/foley.wav \
     -filter_complex "[0:a]volume=0.94[a];[1:a]volume=0.34[f];[a][f]amix=inputs=2:duration=first:normalize=0,alimiter=limit=0.87:level=false" \
     -c:a pcm_s16le stages/02_audio/output/audio_vintage_mix.wav
   ```

## Outputs

- `output/music.wav` — procedural score (natural clock)
- `output/mix.wav` — main audio master (natural clock; voice + score + cues, ≈−14 LUFS)
- `output/foley.wav` — paper foley for the vintage cut (1.5× clock)
- `output/base_main.wav` — main 1.5× master extracted for vintage reuse
- `output/audio_vintage_mix.wav` — vintage audio master (1.5× clock; measured −14.6 LUFS / −1.8 dBTP before AAC)

WAVs are git-ignored. Skipping steps leaves missing files named in this contract.

## Check

A person listens to 30 s of `output/mix.wav` and `output/audio_vintage_mix.wav` and confirms the narration sits
clearly over the music/foley; loudness measurement
(`ffmpeg -i <wav> -af loudnorm=I=-14:TP=-1.2:print_format=summary -f null -`) reports integrated within ±1 LU of
−14 and true peak ≤ −1 dBTP. Write `output/check.md` — first line `pass` (or `fail: <why>`), then the measured
numbers. Only a `pass` lets `03_render` start.
