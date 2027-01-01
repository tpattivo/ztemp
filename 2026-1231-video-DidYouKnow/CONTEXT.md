# Bạn Có Biết? 2026 — the pipeline

The flow in one line: **script & voice → score & mix → preview & render both cuts → 1.5× mux & delivery**.

| Stage | Job | Output |
|---|---|---|
| `stages/01_script` | script → timeline, voice, events, SRT | `stages/01_script/output/` |
| `stages/02_audio` | score, foley, main mix, vintage audio mix | `stages/02_audio/output/` |
| `stages/03_render` | sync timeline → QA stills → 480p previews → 1080p raws | `stages/03_render/output/` |
| `stages/04_deliver` | speed 1.5×, mux audio, posters, final checks | `out/` (delivery shelf) |

Each stage's own `CONTEXT.md` holds its exact inputs, commands, outputs and check.

- **Factory (stable, every run):** `_shared/video-rules.md`, `_shared/sources.md`, `_shared/tooling.md`,
  `setup/.env`, `tools/` (vendored engines), `.agents/skills/`, and the two cut references under
  `stages/03_render/references/` (`main/`, `vintage-collage/`).
- **Product (new each run):** each stage's `output/`; final deliverables land in `out/`.

**Status is whatever exists:** a stage is complete when its `output/` holds the listed artifacts and its
`check.md` says `pass`. Generated media in `stages/*/output/` (wav, mp4, stills) is git-ignored; contracts,
timeline, SRT, events, posters and ledger are tracked.

## Deliberate deviations from the default ICM template (and why)

- **`out/` stays at the root as 04_deliver's output shelf** — keeps the documented, externally linked deliverable
  paths (`out/ban-co-biet-2026-vi*.mp4`, `out/poster*.jpg`) stable across the restructure.
- **`tools/` and `.agents/skills/` stay at the root** — project rule: skills live only in `.agents/skills`,
  vendored engines under `tools/`; ICM's `_tools/` holds only the workspace's own scripts and checks.
- **Each cut folder keeps its own `timeline.json` copy** — the renderer mounts only the target page's folder, so
  relative `fetch('timeline.json')` cannot reach `stages/01_script/output/`; `_tools/sync_timeline.py` keeps both
  copies identical to the canonical output (one source of truth, generated copies).
- **The vintage cut's audio clock is 1.5×** — its foley/mix is aligned to the extracted main-cut master
  (`base_main.wav`), while `mix.wav` for the main cut stays on the natural clock; both are stated in `02_audio`
  and `04_deliver` contracts.
