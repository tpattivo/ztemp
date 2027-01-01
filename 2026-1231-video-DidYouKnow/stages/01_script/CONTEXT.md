# 01_script — script, voice, timeline, subtitles

One job: turn a run's authored script and parameters into the timed narration, cue list and subtitles.

## Inputs

- Working (this run): `run/{run}/run.json` (language, voice/accent, TTS engine, speed), `run/{run}/script.json`
  (per-beat copy and holds), `run/{run}/sources.md` (fact ↔ source ledger every figure must trace to)
- Reference (every run): `../../_shared/video-rules.md` (standing evidence/credits rules)
- Reference (every run): `../../_shared/tooling.md` (portable ffmpeg resolution)
- Reference (every run): `../../setup/.env` (Google TTS key), `../../setup/.env.local` (optional tool paths),
  `../../setup/questionnaire.md`
- Reference (every run): `references/source/orig.en.vtt`, `references/source/orig.en-en.vtt` (original 2018 film
  subtitles for fact/style reference; `references/source/orig.mp4` is kept locally, git-ignored)

Do NOT load: other stages' outputs, `tools/`, the whole `_shared/` folder, QA stills.

## Process

Run from the workspace root; `RUN=<run-id>` is the folder under `run/` (see `../../run/CONTEXT.md`).

1. Confirm the key and quota: `python -I _tools/tts_quota.py --run "$RUN"` (expects `setup/.env`; reports
   valid probe and available voices for the run's language).
2. Edit `run/$RUN/script.json` (copy per beat, holds) and `run/$RUN/run.json` (`lang`, `voice`,
   `voice_fallback`, `tts_engine`, `edge_voice`, `rate`, `speed`, `subtitle_name`, optional `pronounce`).
   `pronounce` maps display tokens to TTS-only respellings (`{"AI": "Ây Ai"}`): the audio says the respelling,
   while subtitles and on-screen words keep the display token (`AI`) and its timings. Any changed number must
   already be sourced in `run/$RUN/sources.md`.
3. `python -I _tools/tts.py --run "$RUN"` → writes `run/$RUN/01_script/timeline.json`,
   `voice.wav`, `<subtitle_name>.srt`, updates `tts_usage.json`; clips cache in
   `run/$RUN/01_script/cache/voice/` (delete one `cache/voice/<ID>.*` pair to force a beat to re-synthesize).
4. `python -I _tools/make_events.py --run "$RUN"` → `run/$RUN/01_script/events.json`.
5. `python -I _tools/sync_timeline.py --run "$RUN"` → copies the timeline beside each cut page listed in
   `run.json` `cuts` (under `../../stages/03_render/references/<cut>/`).

## Outputs (all under `run/<id>/01_script/`)

- `timeline.json` — beat/word timings on the natural-speed clock (`duration`, `speed` fields)
- `voice.wav` — narration, 48 kHz (git-ignored)
- `events.json` — whoosh/stamp cue list derived from the timeline
- `<subtitle_name>.srt` — subtitles already scaled to the run's final speed
- `tts_usage.json` — character ledger

## Check

A person reads the SRT against `script.json` and confirms every figure traces to `run/<id>/sources.md`;
`python -I _tools/tts_quota.py --run "$RUN"` reports the key valid and the ledger matches the run; timeline
`duration` / `speed` match `run.json` (`target_duration_s` is the expected final length). Write
`run/<id>/01_script/check.md` — first line `pass` (or `fail: <why>`), then the date and what was checked.
Only a `pass` lets `02_audio` start.
