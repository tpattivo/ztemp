# Bạn Có Biết? 2026 — workspace entry

Vietnamese ~3-minute "Did You Know? 2026" motion-graphics film for the Evotek New Year Party.
Two code-drawn cuts (main + Vintage Engraving Collage) share one script, timeline, voice and sources.
Deliverables: `out/ban-co-biet-2026-vi.mp4`, `out/ban-co-biet-2026-vi-vintage-collage.mp4`,
`out/poster.jpg`, `out/poster-vintage-collage.jpg`; subtitles: `stages/01_script/output/did-you-know-2026.vi.srt`.

## Where things live

| Folder | What it holds |
|---|---|
| `stages/` | the pipeline in execution order: `01_script`, `02_audio`, `03_render`, `04_deliver` |
| `_shared/` | factory: `video-rules.md`, `sources.md`, `tooling.md` — stable reference every run reads |
| `_tools/` | scripts the stages call (`tts.py`, `music.py`, `foley_vintage.py`, `snap*.mjs`, `sync_timeline.py`, `links.py`, `index.py`) |
| `setup/` | one-time configuration: `.env` (Google TTS key), `questionnaire.md` |
| `out/` | delivery shelf: final MP4s (git-ignored) + posters |
| `tools/` | vendored skill engines (`explainer-video`, `rea-video`, `motion-skills`, `lemo-opuscar`, `icm-architect`) |
| `.agents/skills/` | project-only agent skills (never install globally) |

## Route by what just happened

| If | Go to | Then stop at |
|---|---|---|
| starting / changing script, voice, subtitles | [stages/01_script/CONTEXT.md](stages/01_script/CONTEXT.md) | its Check |
| script, timeline and voice passed | [stages/02_audio/CONTEXT.md](stages/02_audio/CONTEXT.md) | its Check |
| audio passed, or asked for QA / re-render | [stages/03_render/CONTEXT.md](stages/03_render/CONTEXT.md) | its Check (480p preview first) |
| preview passed, or asked for final MP4s | [stages/04_deliver/CONTEXT.md](stages/04_deliver/CONTEXT.md) | its Check |
| asked for status | scan `stages/*/output/` and `out/` | report what exists / `check.md` verdicts |
| need rules, sources, tool gotchas | [_shared/CONTEXT.md](_shared/CONTEXT.md) | the named file |
| key, voice, speed setup | [setup/CONTEXT.md](setup/CONTEXT.md) | `setup/questionnaire.md` |
| which script does what | [_tools/CONTEXT.md](_tools/CONTEXT.md) | the named script |

## The one rule

Nothing moves to the next stage until the previous stage's Check passes; check the 480p preview (or QA stills)
before any 1080p render; every fact slide shows its source; no "Lấy cảm hứng từ…" line; keep the code-drawn
credit line; all visuals 100% code-drawn. Full rules: [`_shared/video-rules.md`](_shared/video-rules.md).
