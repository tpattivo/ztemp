# run/ — the run shelf (products)

One job: one folder per **run** (a version of the film: its own parameters, script, fact ledger and stage
outputs). Runs are independent and can coexist — a vintage cut at 1.5× today, a timeline cut at 0.5× or a
10-minute version tomorrow.

## Naming

`<YYMMDD>-<short-desc>`, unique, lowercase with hyphens — e.g. `260101-vintage-collage`,
`270101-vi-1p25x-main-vintage`. The name is the run id used by `--run <id>`.

## Anatomy of a run

| Path | Role |
|---|---|
| `run.json` | **One home for run parameters:** `lang`, `voice` / `voice_fallback`, `tts_engine` / `rate`, `speed`, `target_duration_s`, `pronounce` (TTS-only respellings such as `{"AI": "Ây Ai"}`; display copy untouched), `music` (`bgm_gain`, `duck_db`), `cuts`, `output` (`width`, `height`, `fps`), `preview` (`natural_fps`, `scale`), `subtitle_name`, `deliverables`, `posters` |
| `script.json` | content only: `title`, `intro_hold`, `outro_hold`, `beats` (Vietnamese/other language copy, scene, gap) |
| `sources.md` | fact ↔ public source ledger for every number on screen |
| `01_script/` | stage 1 outputs: `timeline.json`, `events.json`, `<subtitle_name>.srt`, `tts_usage.json`, `check.md` (+ ignored `voice.wav`, `cache/`) |
| `02_audio/` | stage 2 outputs: `music.wav`, `foley.wav`, `base_main.wav`, `audio_vintage_mix.wav` (ignored), `check.md` |
| `03_render/` | stage 3 outputs: `qa/`, `qa-vintage/`, `preview/`, `main.raw.mp4`, `vintage.raw.mp4` (ignored), `check.md` |
| `04_deliver/` | stage 4 `check.md` |
| `out/` | delivery shelf: final MP4s (git-ignored) + posters (tracked) |

## Start a new run

1. Copy the skeleton: `cp -r _templates/run run/<YYMMDD-short-desc>/` (or copy an existing run folder).
2. Set `id`, `description`, `lang`, `voice`, `speed`, `target_duration_s`, `cuts`, output/deliverable names
   in `run/<id>/run.json`; write `script.json` and `sources.md`. Use only cut references that exist under
   `stages/03_render/references/` (add one there if the run needs a new style).
3. Run the pipeline stages in order with `--run <id>`; each stage's Check writes `check.md` in that stage
   folder under the run.

## Status

Lives on disk: a stage is complete when its folder holds the listed artifacts and its `check.md` first line
is `pass`. `out/` holds the delivered MP4s/posters.

## Check

Every run has a valid `run.json` (id matches folder name) + `script.json` + `sources.md`; stage `check.md`
files exist as stages complete; no `*.mp4`/`*.wav` tracked in git.
