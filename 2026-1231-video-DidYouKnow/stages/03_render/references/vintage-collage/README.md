# Bạn Có Biết? 2026 — Vintage Engraving Collage cut

Style reference for the vintage cut of the film, built with the `lemo-opuscar` skill (`vintage-collage` style,
library vendored at `tools/lemo-opuscar`). A run selects this cut when `run/<id>/run.json` `cuts` contains
`vintage-collage`; it shares that run's script, timeline, parameters and fact ledger (`sources.md`) with the
main cut. Specs (size, fps, speed, deliverable names) come from `run.json`; all visuals are 100% drawn in code.

- **Deliverable / poster / subtitles:** per run — `run/<id>/out/<deliverable>` (from `run.json`) and
  `run/<id>/01_script/<subtitle_name>` (one SRT for every cut of the run)
- **Treatment:** [`TREATMENT.md`](TREATMENT.md)

## Files (this cut reference)

| File | Role |
| :--- | :--- |
| `index.html` | Canvas 2D collage engine: paper physics (cut edge, two shadows, paper back), torn slips, ransom letters, typewriter, data engravings (bars/ring/curve), 18 scenes, rostrum camera, seam-wipe transitions, per-slide source footer. Loads `timeline.json`, `fonts/`, `parts/` relative to this folder. |
| `bake.py` | Procedural sprite bake (numpy + Pillow, scipy-free): old-paper table, torn colour sheets, "found print" cut-outs with copperplate swelling-line engraving, hatch tile. → `parts/*.png` + `parts/manifest.json` |
| `parts/` | Baked sprites + manifest (tracked; regenerate with `python stages/03_render/references/vintage-collage/bake.py`) |
| `fonts/` | Playfair Display + IBM Plex Mono (OFL, Vietnamese subsets) with license texts |
| `timeline.json` | Synced copy of the run's `run/<id>/01_script/timeline.json` (via `python -I _tools/sync_timeline.py --run <id>`; the renderer mounts only this folder) |

## Build / render

Run all commands from the workspace root; stage contracts own the full commands:

- **Bake sprites** (only if `parts/` is missing or `bake.py` changed):
  `python stages/03_render/references/vintage-collage/bake.py`
- **QA stills:** `node _tools/snap-vintage.mjs --run <id> --frac 0.8` → `run/<id>/03_render/qa-vintage/`
- **480p preview then full raw + final encode:** [`stages/03_render/CONTEXT.md`](../../CONTEXT.md) and
  [`stages/04_deliver/CONTEXT.md`](../../../04_deliver/CONTEXT.md) (preview-first is mandatory).

## Notes

- Audio: the vintage cut reuses the main cut's narration + music master (`base_main.wav`, extracted from the run's
  main final) plus a procedural paper-foley layer (`_tools/foley_vintage.py`); both live in `run/<id>/02_audio/`.
  With `GOOGLE_TTS_API_KEY` in `setup/.env`, `python -I _tools/tts.py --run <id>` can regenerate the voice if needed.
- Scratch outputs (`.wav`, `.mp4`, previews, stills) are git-ignored; `parts/` and this reference are tracked so a
  re-render needs no bake.
- Main cut reference: [`../main/index.html`](../main/index.html); standing rules: [`_shared/video-rules.md`](../../../../_shared/video-rules.md).
