# Tooling & environment notes

## Vendored engines (`tools/`, offline copies)

| Folder | Source | Used for |
|---|---|---|
| `tools/explainer-video` | <https://github.com/doorlessai/explainer-video> | renderer, `mix_master.py`, browser launcher (`playwright-core` already `npm install`-ed; uses system Chrome/Edge) |
| `tools/rea-video` | <https://github.com/JuneYaooo/rea-video> | reference skill engine |
| `tools/motion-skills` | <https://github.com/iart-ai/motion-skills> | reference animations/skills engine |
| `tools/lemo-opuscar` | <https://github.com/lemomo-ai/lemo-opuscar> | style library (lean copy: guides, `core/`, `styles/*/STYLE.md`, `vintage-collage` demo) |
| `tools/icm-architect` | <https://github.com/RinDig/icm-architect> | ICM method references, templates and scripts (`links.py`, `index.py`) |

- **Skills live only in `.agents/skills/`** (project-only, universal `.agents` path). Never install skills to
  `~/.zcode/skills`, `~/.agents/skills`, `~/.claude/...` or other global locations. When adding a skill, vendor it
  under `tools/` and copy the skill folder into `.agents/skills/`.
- `lemo-opuscar` is used as a style/reference library only. Run its setup with
  `LEMO_OPUSCAR_HOME="$PWD/tools/lemo-opuscar"` (never clone to `~/lemo-opuscar`); its own `.venv`/Chromium tier
  is not installed and not needed — rendering goes through `tools/explainer-video`.
- `icm-architect` checks: `python -I _tools/links.py . --skip tools` (vendored docs are skipped because the lean
  lemo copy deliberately omits upstream demo links), `python -I _tools/index.py` if an index is needed.

## Renderer facts & gotchas

- `render-video.mjs` spawns bare `ffmpeg`. On this machine ffmpeg 7.1 lives at
  `C:/Program Files/File Converter/ffmpeg.exe`, which is not on the default Git Bash PATH — prepend
  `C:/Program Files/File Converter` to `PATH` when rendering, or call the absolute path for final encodes.
- The renderer resolves the target relative to the **current working directory** (run commands from the workspace
  root). For a target outside `tools/explainer-video`, it mounts only the target page's own folder at `/external/`;
  therefore every relative asset (`timeline.json`, `parts/`, `fonts/`) must stay inside that cut folder.
- `--scale 0.444` yields an 852×480 raster (verified); `--fps 12` at natural clock + `setpts=PTS/1.5` yields 18 fps.
  Final master: `--scale 1 --fps 20` → exact 30 fps after 1.5×.
- The renderer pipes JPEG frames into `libx264 -preset fast -crf 18` (20 fps natural clock ≈ 15–20 min for the
  279.6 s film; always preview at 480p first).
- Vintage-cut sprites are baked once at 1.5× world resolution; `references/vintage-collage/bake.py`,
  `_tools/foley_vintage.py` and `_tools/music.py` use only **numpy (+ Pillow)** (the default Python 3.13 here has no
  scipy) — keep them scipy-free.
- `tools/explainer-video/core/audio/mix_master.py` is locally patched: fast `uniform_filter1d` ducking, plus
  `--bgm-file` and `--duck-db` options. Keep those patches if the vendored engine is ever re-cloned.
- edge-tts frequently returns WebSocket error 1006; Google TTS is primary and works reliably.

## Git & media hygiene

- `*.mp4` is git-ignored everywhere (`out/`, stage outputs, previews). Final MP4s live on disk only.
- Generated audio/stills/raw renders under `stages/*/output/` and `stages/01_script/cache/` are git-ignored;
  contracts, `timeline.json`, `events.json`, SRT, usage ledger, posters and baked `parts/` are tracked.
- `.env` **is tracked** at `setup/.env` by explicit owner decision (2027-01-01).
