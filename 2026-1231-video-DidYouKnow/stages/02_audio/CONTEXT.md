# 02_audio — score, foley and mixes

One job: turn a run's timeline, voice, cues and foley into a finished audio master for each cut the run uses.

## Inputs

- Working (this run): `run/{run}/run.json` (music levels), `run/{run}/01_script/timeline.json`,
  `run/{run}/01_script/voice.wav`, `run/{run}/01_script/events.json`
- Working (this run, vintage reuse): `run/{run}/out/<main deliverable>` (existing main final master, audio
  extracted to `base_main.wav`; if absent, build the main cut first and extract from `mix.wav` sped by the
  run's `speed`)
- Reference (every run): `../../_shared/video-rules.md` (§ Sound), `../../_shared/tooling.md`
  (portable ffmpeg resolution, mix_master patches)

Do NOT load: cut render pages, `references/source/` of 01, other `_shared/` files.

## Process

Run from the workspace root; `RUN=<run-id>`, `R=run/$RUN`.

1. Main score: `python -I _tools/music.py --run "$RUN"` → `$R/02_audio/music.wav` (reads the run timeline for
   section energy).
2. Main mix on the natural clock (always `--voice-offset 0`; keep the local `mix_master.py` patches
   `--bgm-file` and `--duck-db`; levels come from `run.json` `music`):

   ```bash
   export PATH="$(python -I _tools/runlib.py --ffmpeg-dir):$PATH"
   D=$(python -I _tools/runlib.py --run "$RUN" --timeline-duration)
   BG=$(python -I _tools/runlib.py --run "$RUN" --bgm-gain)
   DK=$(python -I _tools/runlib.py --run "$RUN" --duck-db)
   python tools/explainer-video/core/audio/mix_master.py --duration $D --bgm none \
     --bgm-file "$R/02_audio/music.wav" --bgm-gain $BG --duck-db $DK \
     --voice "$R/01_script/voice.wav" --voice-offset 0 \
     --events-json "$R/01_script/events.json" --out "$R/02_audio/mix.wav"
   ```

3. Vintage foley (on the run's final clock, lines up with `base_main.wav`):
   `python -I _tools/foley_vintage.py --run "$RUN"` → `$R/02_audio/foley.wav`.
4. Extract the main final-clock master for vintage reuse (portable ffmpeg via the `PATH` export above):

   ```bash
   MAIN=$(python -I _tools/runlib.py --run "$RUN" --deliverable main)
   ffmpeg -y -i "$R/out/$MAIN" -vn -ac 2 -ar 48000 "$R/02_audio/base_main.wav"
   ```

5. Vintage audio mix:

   ```bash
   ffmpeg -y -i "$R/02_audio/base_main.wav" -i "$R/02_audio/foley.wav" \
     -filter_complex "[0:a]volume=0.94[a];[1:a]volume=0.34[f];[a][f]amix=inputs=2:duration=first:normalize=0,alimiter=limit=0.87:level=false" \
     -c:a pcm_s16le "$R/02_audio/audio_vintage_mix.wav"
   ```

## Outputs (all under `run/<id>/02_audio/`)

- `music.wav` — procedural score (natural clock)
- `mix.wav` — main audio master (natural clock; voice + score + cues, ≈−14 LUFS)
- `foley.wav` — paper foley for the vintage cut (run's final clock)
- `base_main.wav` — main final-clock master extracted for vintage reuse
- `audio_vintage_mix.wav` — vintage audio master (run's final clock)

WAVs are git-ignored. Skipping steps leaves missing files named in this contract.

## Check

A person listens to 30 s of `mix.wav` and `audio_vintage_mix.wav` and confirms the narration sits clearly
over the music/foley; loudness measurement
(`ffmpeg -i <wav> -af loudnorm=I=-14:TP=-1.2:print_format=summary -f null -`) reports integrated within ±1 LU of
−14 and true peak ≤ −1 dBTP. Write `run/<id>/02_audio/check.md` — first line `pass` (or `fail: <why>`), then
the measured numbers. Only a `pass` lets `03_render` start.
