# Bạn Có Biết? 2026 — the pipeline

The factory flow in one line: **script & voice → score & mix → preview & render cuts → speed-up & mux & delivery**.
One execution of that flow is a **run** under `run/<YYMMDD-short-desc>/`; every run carries its own
parameters (`run.json`), script, fact ledger and outputs. The pipeline itself is stable.

| Stage | Job | Run outputs |
|---|---|---|
| `stages/01_script` | script → timeline, voice, events, SRT | `run/<id>/01_script/` |
| `stages/02_audio` | score, foley, main mix, vintage audio mix | `run/<id>/02_audio/` |
| `stages/03_render` | sync timeline → QA stills → 480p previews *(+ raw masters only on human request)* | `run/<id>/03_render/` |
| `stages/04_deliver` | speed-up, mux audio, posters, final checks | `run/<id>/out/`, `run/<id>/04_deliver/check.md` |

Each stage's own `CONTEXT.md` holds its exact inputs, commands, outputs and check; commands take
`--run <id>` (see [`run/CONTEXT.md`](run/CONTEXT.md)).

- **Factory (stable, every run):** `_shared/video-rules.md`, `_shared/tooling.md`, `setup/`, `tools/`
  (vendored engines), `.agents/skills/`, `stages/*/CONTEXT.md`, cut references under
  `stages/03_render/references/`, and `_templates/run/`.
- **Product (new each run):** everything inside `run/<id>/` — parameters, script, sources, stage outputs
  and `out/` deliverables.

**Status is whatever exists:** a stage is complete when its folder holds the listed artifacts and its
`check.md` says `pass`. Generated media (wav, mp4, stills, cache) is git-ignored; contracts, `run.json`,
`script.json`, `sources.md`, timeline, SRT, events, posters, `check.md` and ledger are tracked.

## Deliberate deviations from the default ICM template (and why)

- **`run/` shelf at the root** — the unit of work is a run, not a single film, so products live per run
  (`run/<id>/out/` instead of a single root `out/`).
- **`tools/` and `.agents/skills/` stay at the root** — project rule: skills live only in `.agents/skills`,
  vendored engines under `tools/`; ICM's `_tools/` holds only the workspace's own scripts and checks.
- **Each cut reference keeps its own `timeline.json` copy** — the renderer mounts only the target page's
  folder, so relative `fetch('timeline.json')` cannot reach `run/<id>/01_script/`; `_tools/sync_timeline.py`
  keeps the copies synced to the run's canonical timeline (one source of truth, generated copies).
- **The vintage cut's audio clock is the run's final clock** — its foley/mix is aligned to the extracted
  main-cut master (`base_main.wav`), while `mix.wav` for the main cut stays on the natural clock; stated in
  `02_audio` and `04_deliver` contracts.
