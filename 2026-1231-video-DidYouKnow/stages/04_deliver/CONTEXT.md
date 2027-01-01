# 04_deliver — speed 1.5×, mux, posters, delivery

One job: turn the two raw masters and audio into final 1.5× MP4s, posters and a final probe.

## Inputs

- Working (this run): `../03_render/output/main.raw.mp4`, `../03_render/output/vintage.raw.mp4`,
  `../02_audio/output/audio_vintage_mix.wav`, `../01_script/output/did-you-know-2026.vi.srt`
- Reference (every run): `../../_shared/video-rules.md` (deliverable specs, credits/sources, no "Lấy cảm hứng từ"),
  `../../_shared/tooling.md` (ffmpeg path)

Do NOT load: cut source code (`../03_render/references/`), `references/source/`, audio scripts.

## Process

1. Main final (raw audio is on the natural clock → `atempo=1.5` with the video `setpts=PTS/1.5`):

   ```bash
   ffmpeg -y -i stages/03_render/output/main.raw.mp4 -vf "setpts=PTS/1.5" -af "atempo=1.5" -r 30 \
     -c:v libx264 -preset medium -crf 19 -pix_fmt yuv420p -c:a aac -b:a 192k -movflags +faststart \
     out/ban-co-biet-2026-vi.mp4
   ```

2. Vintage final (raw is silent and natural clock; `audio_vintage_mix.wav` is already 1.5×; subtle film grain):

   ```bash
   ffmpeg -y -i stages/03_render/output/vintage.raw.mp4 -i stages/02_audio/output/audio_vintage_mix.wav \
     -filter_complex "[0:v]setpts=PTS/1.5,fps=30,noise=alls=3:allf=t+u[v]" -map "[v]" -map 1:a \
     -c:v libx264 -preset medium -crf 19 -pix_fmt yuv420p -c:a aac -b:a 192k -movflags +faststart \
     -shortest out/ban-co-biet-2026-vi-vintage-collage.mp4
   ```

3. Posters: `out/poster.jpg` (main, from a title/hook frame) and `out/poster-vintage-collage.jpg` (vintage title
   frame, e.g. `out` still `stages/03_render/output/qa-vintage/B0_*.png` or a frame grabbed with `ffmpeg -ss`).
4. Subtitles are already the deliverable at `../01_script/output/did-you-know-2026.vi.srt` — do not copy/duplicate
   (one home per fact; README links to it).

## Outputs

- `../../out/ban-co-biet-2026-vi.mp4` — main final, 1920×1080, 30 fps, ~186.4 s, H.264 + AAC (git-ignored)
- `../../out/ban-co-biet-2026-vi-vintage-collage.mp4` — vintage final, same specs (git-ignored)
- `../../out/poster.jpg`, `../../out/poster-vintage-collage.jpg` — tracked posters
- `out/` is the delivery shelf kept at the workspace root on purpose (documented in `../../CONTEXT.md`).

## Check

Script: `ffmpeg -i` / `ffprobe` on both finals shows 1920×1080, 30 fps, ≈186.4 s, H.264 + AAC; loudness
(`ffmpeg -i <mp4> -vn -af loudnorm=I=-14:TP=-1.2:print_format=summary -f null -`) reports ≈−14 LUFS integrated
and true peak ≤ −1 dBTP. Person: watch the first 30 s and the last 30 s of both cuts, confirm the source footer
and the credit line "Làm mới cho năm 2026 bởi Evotek · Lời bình tiếng Việt, hình ảnh vẽ 100% bằng code" are intact
and no "Lấy cảm hứng từ…" line exists. Write `check.md` in this folder — first line `pass` (or `fail: <why>`),
then the measured numbers. Only a `pass` means the run is delivered.
