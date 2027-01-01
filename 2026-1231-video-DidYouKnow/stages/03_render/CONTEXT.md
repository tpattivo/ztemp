# 03_render — render both cuts (preview first)

One job: turn the timeline and audio into QA stills, 480p previews and (only after a pass) 1080p raw masters.

## Inputs

- Working (this run): `../01_script/output/timeline.json`, `../02_audio/output/mix.wav`,
  `../02_audio/output/audio_vintage_mix.wav`
- Reference (every run): `../../_shared/video-rules.md` (§ Preview-first rendering, § Style),
  `../../_shared/tooling.md` (ffmpeg path, renderer mounts only the cut folder)
- Reference (every run): `references/main/index.html`, `references/main/timeline.json`,
  `references/vintage-collage/index.html`, `references/vintage-collage/bake.py`,
  `references/vintage-collage/timeline.json`, `references/vintage-collage/parts/`,
  `references/vintage-collage/fonts/`, `references/vintage-collage/TREATMENT.md`,
  `references/vintage-collage/README.md`

Do NOT load: `tools/lemo-opuscar` guides, `references/source/`, the whole `_shared/` folder.

## Process

1. Sync the timeline beside both cut pages: `python _tools/sync_timeline.py`.
2. QA stills first (cheapest check):
   - main: `node _tools/snap.mjs --frac 0.72` → `output/qa/`
   - vintage: `node _tools/snap-vintage.mjs --frac 0.8` → `output/qa-vintage/`
3. **480p preview (852×480; mandatory before any 1080p render)** — needs `ffmpeg` on PATH:

   ```bash
   # main (natural-clock audio embedded in the raw, then sped 1.5x)
   node tools/explainer-video/core/render/render-video.mjs stages/03_render/references/main/index.html \
     --aspect 16:9 --fps 12 --scale 0.444 --duration 279.608 --audio stages/02_audio/output/mix.wav \
     --out stages/03_render/output/preview/main.raw.mp4
   ffmpeg -y -i stages/03_render/output/preview/main.raw.mp4 -vf "setpts=PTS/1.5" -af "atempo=1.5" -r 18 \
     -c:v libx264 -preset veryfast -crf 27 -pix_fmt yuv420p -c:a aac -b:a 128k -movflags +faststart \
     stages/03_render/output/preview/main.preview.mp4

   # vintage (silent raw; mux the 1.5x-clock audio)
   node tools/explainer-video/core/render/render-video.mjs stages/03_render/references/vintage-collage/index.html \
     --aspect 16:9 --fps 12 --scale 0.444 --duration 279.608 \
     --out stages/03_render/output/preview/vintage.raw.mp4
   ffmpeg -y -i stages/03_render/output/preview/vintage.raw.mp4 -i stages/02_audio/output/audio_vintage_mix.wav \
     -filter_complex "[0:v]setpts=PTS/1.5,fps=18[v]" -map "[v]" -map 1:a \
     -c:v libx264 -preset veryfast -crf 27 -pix_fmt yuv420p -c:a aac -b:a 128k -movflags +faststart \
     -shortest stages/03_render/output/preview/vintage.preview.mp4
   ```

4. Only after `output/check.md` says `pass` for the previews — render the 1080p raws (natural clock, 20 fps → exact
   30 fps after 1.5×):

   ```bash
   node tools/explainer-video/core/render/render-video.mjs stages/03_render/references/main/index.html \
     --aspect 16:9 --fps 20 --duration 279.608 --audio stages/02_audio/output/mix.wav \
     --out stages/03_render/output/main.raw.mp4
   node tools/explainer-video/core/render/render-video.mjs stages/03_render/references/vintage-collage/index.html \
     --aspect 16:9 --fps 20 --duration 279.608 --out stages/03_render/output/vintage.raw.mp4
   ```

## Outputs

- `output/main.raw.mp4` — 1080p 20 fps natural-clock master with natural-clock main audio
- `output/vintage.raw.mp4` — 1080p 20 fps natural-clock silent master
- `output/preview/main.preview.mp4`, `output/preview/vintage.preview.mp4` — 852×480 drafts
- `output/qa/`, `output/qa-vintage/` — stills per beat
- All of `output/` is git-ignored.

## Check

A person watches both 480p previews end to end: no text overflow/overlap, source footer legible on every fact
beat, transitions clean, narration in sync, credits line intact. Write `output/check.md` — first line `pass` (or
`fail: <why>`), then which preview/stills were checked. Only a `pass` lets `04_deliver` start, and a `pass` on the
previews is what unlocks the two 1080p raw renders above.
