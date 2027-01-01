# _tools — scripts the stages call

One job: hold the workspace's own runnable scripts; run every command from the workspace root.
Every script accepts `--run <id>` (or `RUN_ID`); with a single run under `run/` it defaults to that run.

| Script | Called by | Does |
|---|---|---|
| `runlib.py` | all tools / stage shell setup | resolves a run (`run/<id>/run.json`, `script.json`), prints derived values (`--speed`, `--timeline-duration`, `--capture-fps`, `--preview-fps`, `--deliverable <cut>`, `--poster <cut>`, …), resolves ffmpeg/ffprobe portably (`--ffmpeg`, `--ffmpeg-dir`) |
| `tts.py` | `01_script` | TTS per beat (applies `run.json` `pronounce` to synthesis only, display words kept) → `run/<id>/01_script/{timeline.json, voice.wav, <subtitle_name>.srt}`, cache in `run/<id>/01_script/cache/voice/`, usage ledger |
| `tts_quota.py` | `setup` / `01_script` | verifies the key in `setup/.env`, counts voices for the run's language, runs a synthesis probe, prints the run ledger |
| `make_events.py` | `01_script` | builds `run/<id>/01_script/events.json` (whoosh cue per beat except B0) |
| `sync_timeline.py` | `03_render` | copies the run timeline beside each cut page listed in `run.json` (`stages/03_render/references/<cut>/timeline.json`) |
| `music.py` | `02_audio` | procedural BGM for the run timeline → `run/<id>/02_audio/music.wav` |
| `foley_vintage.py` | `02_audio` | paper foley for the vintage cut (final clock) → `run/<id>/02_audio/foley.wav` |
| `snap.mjs` | `03_render` | QA stills, main cut → `run/<id>/03_render/qa/` |
| `snap-vintage.mjs` | `03_render` | QA stills, vintage cut → `run/<id>/03_render/qa-vintage/` |
| `links.py` | walk test | checks every relative markdown link and contract Inputs path; exit 1 on any broken |
| `index.py` | optional | generates `_index.md` from markdown frontmatter if a shelf grows |

Not here: vendored engines (`../tools/`), cut sprite bake (`../stages/03_render/references/vintage-collage/bake.py`),
mix/master (`../tools/explainer-video/core/audio/mix_master.py`).

## Check

`python -I _tools/links.py . --skip tools` passes (`../_shared/CONTEXT.md`).
