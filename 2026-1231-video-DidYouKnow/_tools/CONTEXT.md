# _tools — scripts the stages call

One job: hold the workspace's own runnable scripts; run every command from the workspace root.

| Script | Called by | Does |
|---|---|---|
| `tts.py` | `01_script` | Google TTS per beat → `stages/01_script/output/{timeline.json, voice.wav, did-you-know-2026.vi.srt}`, cache in `stages/01_script/cache/voice/`, usage ledger |
| `tts_quota.py` | `setup` / `01_script` | verifies the key in `setup/.env`, counts vi-VN voices, runs a 10-char synthesis probe, prints the ledger |
| `make_events.py` | `01_script` | builds `stages/01_script/output/events.json` (whoosh cue per beat except B0) |
| `sync_timeline.py` | `03_render` | copies canonical timeline beside both cut pages (`stages/03_render/references/{main,vintage-collage}/timeline.json`) |
| `music.py` | `02_audio` | procedural 120 BPM BGM → `stages/02_audio/output/music.wav` |
| `foley_vintage.py` | `02_audio` | paper foley for the vintage cut (1.5× clock) → `stages/02_audio/output/foley.wav` |
| `snap.mjs` | `03_render` | QA stills, main cut → `stages/03_render/output/qa/` |
| `snap-vintage.mjs` | `03_render` | QA stills, vintage cut → `stages/03_render/output/qa-vintage/` |
| `links.py` | walk test | checks every relative markdown link and contract Inputs path; exit 1 on any broken |
| `index.py` | optional | generates `_index.md` from markdown frontmatter if a shelf grows |

Not here: vendored engines (`../tools/`), cut sprite bake (`../stages/03_render/references/vintage-collage/bake.py`),
mix/master (`../tools/explainer-video/core/audio/mix_master.py`).

## Check

`python -I _tools/links.py . --skip tools` passes (`../_shared/CONTEXT.md`).
