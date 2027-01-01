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

## ffmpeg / ffprobe (portable, no hardcoded machine paths)

- `_tools/runlib.py` resolves the binaries in this order: `FFMPEG_BIN` / `FFPROBE_BIN` environment variable →
  same key in `setup/.env.local` (untracked, machine-specific) → `setup/.env` → `PATH`. Missing binary raises
  a clear error with setup instructions. Never put a machine path in tracked docs/scripts.
- Configure a machine: install ffmpeg and put it on `PATH`, **or** create `setup/.env.local` with
  `FFMPEG_BIN=/absolute/path/to/ffmpeg` (and `FFPROBE_BIN=...` if needed). `setup/.env.local` is git-ignored.
- Every stage that shells out to ffmpeg starts with
  `export PATH="$(python -I _tools/runlib.py --ffmpeg-dir):$PATH"`. That also lets the vendored renderer's
  bare `"ffmpeg"` resolve, because `mix_master.py` and `render-video.mjs` were locally patched to honor
  `FFMPEG_BIN` (default `"ffmpeg"`) — keep those patches if a vendored engine is re-cloned.
- `python -I _tools/runlib.py --ffmpeg` prints the resolved path; `--ffmpeg-dir` prints its directory.

## Renderer facts & gotchas

- The renderer resolves the target relative to the **current working directory** (run commands from the
  workspace root). For a target outside `tools/explainer-video`, it mounts only the target page's own folder
  at `/external/`; therefore every relative asset (`timeline.json`, `parts/`, `fonts/`) must stay inside that
  cut folder. `_tools/sync_timeline.py --run <id>` copies the run's timeline beside the cuts the run selects.
- Final raster/fps come from `run/<id>/run.json` `output` (`width`, `height`, `fps`). `--scale 1` on the base
  `1920×1080` page yields 1080p; a 480p draft uses `preview.scale` (e.g. `0.444` → 852×480).
- The page runs on the **natural-speed clock**; the final playback speed is the run's `speed`. Capture fps
  for the full master is `output.fps / speed` (`runlib --capture-fps`), so after `setpts=PTS/speed` the output
  is exactly `output.fps`. Preview capture fps is `preview.natural_fps` (`runlib --preview-capture-fps`), and
  the preview encode fps is `preview.natural_fps * speed` (`runlib --preview-fps`).
- The renderer pipes JPEG frames into `libx264 -preset fast -crf 18`; a long film takes many minutes — always
  preview at 480p first.
- Vintage-cut sprites are baked once at a fixed internal world resolution (`B = 1.5` in `bake.py`); that is a
  sprite-resolution constant, unrelated to playback speed. `bake.py`, `_tools/foley_vintage.py` and
  `_tools/music.py` use only **numpy (+ Pillow)** (the default Python 3.13 may have no scipy) — keep them
  scipy-free.
- `tools/explainer-video/core/audio/mix_master.py` is locally patched: fast `uniform_filter1d` ducking, plus
  `--bgm-file`, `--duck-db` and `FFMPEG_BIN` support.
- edge-tts frequently returns WebSocket error 1006; Google TTS is primary and works reliably.

## Git & media hygiene

- `*.mp4` is git-ignored everywhere. Final MP4s live on disk only (per-run `run/<id>/out/`).
- Generated audio/stills/raw renders under `run/<id>/{01_script,02_audio,03_render,out}/` and
  `run/<id>/01_script/cache/` are git-ignored; contracts, `run.json`, `script.json`, `sources.md`,
  `timeline.json`, `events.json`, SRT, usage ledger, `check.md` files, posters and baked `parts/` are tracked.
- `.env` **is tracked** at `setup/.env` by explicit owner decision (2027-01-01); machine tool paths go in the
  ignored `setup/.env.local`.
