# Bạn Có Biết? 2026 — workspace entry

"Did You Know? 2026" motion-graphics film for the Evotek New Year Party. A factory of stage contracts
(`stages/`) produces independent **runs** under `run/<YYMMDD-short-desc>/` — each run owns its own
parameters (language, voice, speed, duration, cuts, outputs), script, sources and stage outputs.
Current run: `run/261231-vi-1p5x-main-vintage/` → deliverables in its `out/` shelf.

## Where things live

| Folder | What it holds |
|---|---|
| `run/` | runs (products): `run/<id>/{run.json, script.json, sources.md, 01_script..04_deliver, out}` |
| `stages/` | the factory pipeline contracts in order: `01_script`, `02_audio`, `03_render`, `04_deliver` + cut references |
| `_shared/` | factory reference: `video-rules.md`, `tooling.md` — stable across runs |
| `_tools/` | scripts the stages call (`runlib.py`, `tts.py`, `music.py`, `snap*.mjs`, `sync_timeline.py`, …) |
| `setup/` | one-time machine config: `.env` (Google TTS key), `.env.local` (untracked tool paths), `questionnaire.md` |
| `_templates/run/` | skeleton for a new run (copy into `run/<id>/`) |
| `tools/` | vendored skill engines (`explainer-video`, `rea-video`, `motion-skills`, `lemo-opuscar`, `icm-architect`) |
| `.agents/skills/` | project-only agent skills (never install globally) |

## Route by what just happened

| If | Go to | Then stop at |
|---|---|---|
| starting a new run / changing run params or script | [run/CONTEXT.md](run/CONTEXT.md) → [stages/01_script/CONTEXT.md](stages/01_script/CONTEXT.md) | its Check |
| script, timeline and voice passed | [stages/02_audio/CONTEXT.md](stages/02_audio/CONTEXT.md) | its Check |
| audio passed, or asked for QA / re-render | [stages/03_render/CONTEXT.md](stages/03_render/CONTEXT.md) | its Check (480p preview first) |
| preview passed, or asked for final MP4s | [stages/04_deliver/CONTEXT.md](stages/04_deliver/CONTEXT.md) | its Check |
| asked for status | scan `run/<id>/*/check.md` and `run/<id>/out/` | report what exists / verdicts |
| need standing rules or tool gotchas | [_shared/CONTEXT.md](_shared/CONTEXT.md) | the named file |
| key, ffmpeg path, setup | [setup/CONTEXT.md](setup/CONTEXT.md) | its Check |
| which script does what | [_tools/CONTEXT.md](_tools/CONTEXT.md) | the named script |
| pipeline map | [CONTEXT.md](CONTEXT.md) | — |

## The one rule

Nothing moves to the next stage until the previous stage's Check passes; check the 480p preview (or QA stills)
before any full-resolution render; every fact slide shows its source; no "Lấy cảm hứng từ…" line; keep the
code-drawn credit line; all visuals 100% code-drawn. Full standing rules:
[`_shared/video-rules.md`](_shared/video-rules.md).
