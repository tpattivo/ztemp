# 04_deliver — speed-up, mux, posters, delivery

One job: turn a run's raw masters and audio into final MP4s (at the run's speed/spec), posters and a final probe.
Start only after the human has reviewed the 480p preview and explicitly asked for the full-resolution version.

## Inputs

- Working (this run): `run/{run}/run.json` (speed, output specs, deliverable/poster names),
  `run/{run}/03_render/main.raw.mp4`, `run/{run}/03_render/vintage.raw.mp4`,
  `run/{run}/02_audio/audio_vintage_mix.wav`, `run/{run}/01_script/<subtitle_name>.srt`
- Reference (every run): `../../_shared/video-rules.md` (credits/evidence rules, verification defaults),
  `../../_shared/tooling.md` (portable ffmpeg)

Do NOT load: cut source code (`../../stages/03_render/references/`), `references/source/`, audio scripts.

## Process

Run from the workspace root; `RUN=<run-id>`, `R=run/$RUN`. Only deliver the cuts listed in `run.json` `cuts`.

```bash
export PATH="$(python -I _tools/runlib.py --ffmpeg-dir):$PATH"
SPEED=$(python -I _tools/runlib.py --run "$RUN" --speed)
FPS=$(python -I _tools/runlib.py --run "$RUN" --final-fps)
MAIN=$(python -I _tools/runlib.py --run "$RUN" --deliverable main)
VINT=$(python -I _tools/runlib.py --run "$RUN" --deliverable vintage-collage)
```

1. Main final (raw audio is on the natural clock → `atempo=$SPEED` with video `setpts=PTS/$SPEED`):

   ```bash
   ffmpeg -y -i "$R/03_render/main.raw.mp4" -vf "setpts=PTS/$SPEED" -af "atempo=$SPEED" -r $FPS \
     -c:v libx264 -preset medium -crf 19 -pix_fmt yuv420p -c:a aac -b:a 192k -movflags +faststart \
     "$R/out/$MAIN"
   ```

2. Vintage final (raw is silent and natural clock; `audio_vintage_mix.wav` is already on the final clock;
   subtle film grain):

   ```bash
   ffmpeg -y -i "$R/03_render/vintage.raw.mp4" -i "$R/02_audio/audio_vintage_mix.wav" \
     -filter_complex "[0:v]setpts=PTS/$SPEED,fps=$FPS,noise=alls=3:allf=t+u[v]" -map "[v]" -map 1:a \
     -c:v libx264 -preset medium -crf 19 -pix_fmt yuv420p -c:a aac -b:a 192k -movflags +faststart \
     -shortest "$R/out/$VINT"
   ```

3. Posters: names from `run.json` `posters` (`python -I _tools/runlib.py --run "$RUN" --poster main` /
   `--poster vintage-collage`); grab from a QA still in `$R/03_render/qa*/` or with `ffmpeg -ss`.
4. Subtitles are already the deliverable at `run/<id>/01_script/<subtitle_name>` — do not copy/duplicate
   (one home per fact; README links to it).

## Outputs (all under `run/<id>/`)

- `out/<deliverables>` — final MP4s at `run.json` output specs (`width`×`height`, `fps`, H.264 + AAC,
  git-ignored)
- `out/<posters>` — tracked posters
- `04_deliver/check.md` — tracked verdict

## Check

Script: `ffmpeg -i` / `ffprobe` on the finals shows `run.json` `output` width/height/fps, duration ≈
`target_duration_s`, H.264 + AAC; loudness
(`ffmpeg -i <mp4> -vn -af loudnorm=I=-14:TP=-1.2:print_format=summary -f null -`) reports ≈−14 LUFS integrated
and true peak ≤ −1 dBTP. Person: watch the first 30 s and the last 30 s of each cut, confirm the source
evidence and the credit line "Làm mới cho năm 2026 bởi Evotek · Lời bình tiếng Việt, hình ảnh vẽ 100% bằng code"
are intact and no "Lấy cảm hứng từ…" line exists. Write `run/<id>/04_deliver/check.md` — first line `pass`
(or `fail: <why>`), then the measured numbers. Only a `pass` means the run is delivered.
