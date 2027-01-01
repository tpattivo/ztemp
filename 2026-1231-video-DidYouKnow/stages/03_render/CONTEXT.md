# 03_render — render the run's cuts (preview first)

One job: turn a run's timeline and audio into QA stills and 480p previews for human review; full raw masters
only when a human has explicitly asked for full resolution after watching the preview.

## Inputs

- Working (this run): `run/{run}/run.json` (cuts, output and preview settings, speed),
  `run/{run}/01_script/timeline.json`, `run/{run}/02_audio/mix.wav`,
  `run/{run}/02_audio/audio_vintage_mix.wav`
- Reference (every run): `../../_shared/video-rules.md` (§ Preview-first rendering, § Cut styles),
  `../../_shared/tooling.md` (portable ffmpeg, renderer mounts only the cut folder)
- Reference (every run): `references/main/index.html`, `references/main/timeline.json`,
  `references/vintage-collage/index.html`, `references/vintage-collage/bake.py`,
  `references/vintage-collage/timeline.json`, `references/vintage-collage/parts/`,
  `references/vintage-collage/fonts/`, `references/vintage-collage/TREATMENT.md`,
  `references/vintage-collage/README.md`

Do NOT load: `tools/lemo-opuscar` guides, `references/source/`, the whole `_shared/` folder.

## Process

Run from the workspace root; `RUN=<run-id>`, `R=run/$RUN`. Only render the cuts listed in `run.json` `cuts`
(the commands show both known cuts; skip the ones the run does not use).

1. Portable ffmpeg + derived values:

   ```bash
   export PATH="$(python -I _tools/runlib.py --ffmpeg-dir):$PATH"
   D=$(python -I _tools/runlib.py --run "$RUN" --timeline-duration)
   SPEED=$(python -I _tools/runlib.py --run "$RUN" --speed)
   PSCALE=$(python -I _tools/runlib.py --run "$RUN" --preview-scale)
   PFPS=$(python -I _tools/runlib.py --run "$RUN" --preview-capture-fps)
   POUTFPS=$(python -I _tools/runlib.py --run "$RUN" --preview-fps)
   ```
2. Sync the timeline beside the cut pages: `python -I _tools/sync_timeline.py --run "$RUN"`.
3. QA stills first (cheapest check):
   - main: `node _tools/snap.mjs --run "$RUN" --frac 0.72` → `$R/03_render/qa/`
   - vintage: `node _tools/snap-vintage.mjs --run "$RUN" --frac 0.8` → `$R/03_render/qa-vintage/`
4. **480p preview (mandatory before any full render)** — the preview scale/fps come from `run.json`;
   previews go to `$R/03_render/preview/`:

   ```bash
   mkdir -p "$R/03_render/preview"
   # main (natural-clock audio embedded in the raw, then sped to the final clock)
   node tools/explainer-video/core/render/render-video.mjs stages/03_render/references/main/index.html \
     --aspect 16:9 --fps $PFPS --scale $PSCALE --duration $D --audio "$R/02_audio/mix.wav" \
     --out "$R/03_render/preview/main.raw.mp4"
   ffmpeg -y -i "$R/03_render/preview/main.raw.mp4" -vf "setpts=PTS/$SPEED" -af "atempo=$SPEED" -r $POUTFPS \
     -c:v libx264 -preset veryfast -crf 27 -pix_fmt yuv420p -c:a aac -b:a 128k -movflags +faststart \
     "$R/03_render/preview/main.preview.mp4"

   # vintage (silent raw; mux the already-final-clock audio)
   node tools/explainer-video/core/render/render-video.mjs stages/03_render/references/vintage-collage/index.html \
     --aspect 16:9 --fps $PFPS --scale $PSCALE --duration $D \
     --out "$R/03_render/preview/vintage.raw.mp4"
   ffmpeg -y -i "$R/03_render/preview/vintage.raw.mp4" -i "$R/02_audio/audio_vintage_mix.wav" \
     -filter_complex "[0:v]setpts=PTS/$SPEED,fps=$POUTFPS[v]" -map "[v]" -map 1:a \
     -c:v libx264 -preset veryfast -crf 27 -pix_fmt yuv420p -c:a aac -b:a 128k -movflags +faststart \
     -shortest "$R/03_render/preview/vintage.preview.mp4"
   ```
5. **STOP HERE unless the human explicitly asked for the full resolution** ("render 1080p", "ok final",
   "render bản full"). A preview that looks right is not permission; end the pass by handing the 480p
   previews (`$R/03_render/preview/`) to the human and reporting. Only after that explicit go-ahead — render
   the full raws (natural clock; capture fps = `output.fps / speed`):

   ```bash
   CFPS=$(python -I _tools/runlib.py --run "$RUN" --capture-fps)
   node tools/explainer-video/core/render/render-video.mjs stages/03_render/references/main/index.html \
     --aspect 16:9 --fps $CFPS --duration $D --audio "$R/02_audio/mix.wav" \
     --out "$R/03_render/main.raw.mp4"
   node tools/explainer-video/core/render/render-video.mjs stages/03_render/references/vintage-collage/index.html \
     --aspect 16:9 --fps $CFPS --duration $D --out "$R/03_render/vintage.raw.mp4"
   ```

## Outputs (all under `run/<id>/03_render/`)

- `main.raw.mp4` — full master, natural-clock capture, with natural-clock main audio
- `vintage.raw.mp4` — full master, natural-clock capture, silent
- `preview/main.preview.mp4`, `preview/vintage.preview.mp4` — 480p drafts
- `qa/`, `qa-vintage/` — stills per beat
- All generated render media is git-ignored; `check.md` is tracked.

## Check

A **human** watches the 480p previews end to end: no text overflow/overlap, source on every fact beat legible,
transitions clean, narration in sync, credits line intact. Write `run/<id>/03_render/check.md` — first line
`pass` (or `fail: <why>`), then which preview/stills were checked. A `pass` only means the 480p previews are
ready for review; it does **not** unlock the full-resolution raw renders or `04_deliver` — those wait for the
human's explicit instruction to render full resolution.
