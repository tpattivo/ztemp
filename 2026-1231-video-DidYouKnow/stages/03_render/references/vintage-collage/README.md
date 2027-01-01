# Bạn Có Biết? 2026 — Vintage Engraving Collage cut

Style reference for the vintage cut of the film, built with the `lemo-opuscar` skill (`vintage-collage` style,
library vendored at `tools/lemo-opuscar`). Same Vietnamese narration/script/timeline and sources as the main cut;
all visuals are still 100% drawn in code.

- **Deliverable:** `out/ban-co-biet-2026-vi-vintage-collage.mp4` — 1920×1080, 30 fps, ~3:06 (1.5×), H.264 + AAC.
- **Poster:** `out/poster-vintage-collage.jpg`
- **Subtitles:** `stages/01_script/output/did-you-know-2026.vi.srt` (same narration/timing — one SRT for both cuts)
- **Treatment:** [`TREATMENT.md`](TREATMENT.md)

## Files (this cut reference)

| File | Role |
| :--- | :--- |
| `index.html` | Canvas 2D collage engine: paper physics (cut edge, two shadows, paper back), torn slips, ransom letters, typewriter, data engravings (bars/ring/curve), 18 scenes, rostrum camera, seam-wipe transitions, per-slide source footer. Loads `timeline.json`, `fonts/`, `parts/` relative to this folder. |
| `bake.py` | Procedural sprite bake (numpy + Pillow, scipy-free): old-paper table, torn colour sheets, "found print" cut-outs with copperplate swelling-line engraving, hatch tile. → `parts/*.png` + `parts/manifest.json` |
| `parts/` | Baked sprites + manifest (tracked; regenerate with `python stages/03_render/references/vintage-collage/bake.py`) |
| `fonts/` | Playfair Display + IBM Plex Mono (OFL, Vietnamese subsets) with license texts |
| `timeline.json` | Synced copy of `stages/01_script/output/timeline.json` (via `python _tools/sync_timeline.py`; the renderer mounts only this folder) |

## Build / render

Run all commands from the workspace root; stage contracts own the full commands:

- **Bake sprites** (only if `parts/` is missing or `bake.py` changed):
  `python stages/03_render/references/vintage-collage/bake.py`
- **QA stills:** `node _tools/snap-vintage.mjs --frac 0.8` → `stages/03_render/output/qa-vintage/`
- **480p preview then 1080p raw + final encode:** [`stages/03_render/CONTEXT.md`](../../CONTEXT.md) and
  [`stages/04_deliver/CONTEXT.md`](../../../04_deliver/CONTEXT.md) (preview-first is mandatory).

## Notes

- Audio: the vintage cut reuses the main cut's narration + music master (`base_main.wav`, extracted from the main
  final) plus a procedural paper-foley layer (`_tools/foley_vintage.py`); both live in `stages/02_audio/output/`.
  With `GOOGLE_TTS_API_KEY` in `setup/.env`, `python _tools/tts.py` can regenerate the voice if needed.
- Scratch outputs (`.wav`, `.mp4`, previews, stills) are git-ignored; `parts/` and this reference are tracked so a
  re-render needs no bake.
- Main cut reference: [`../main/index.html`](../main/index.html); rules: [`_shared/video-rules.md`](../../../../_shared/video-rules.md).
