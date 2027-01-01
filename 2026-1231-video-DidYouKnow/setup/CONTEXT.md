# setup — one-time factory configuration

One job: hold the machine-level configuration every stage reads, configured once and reused every run.

## Inputs

- Owner-provided: answers in [`questionnaire.md`](questionnaire.md), the Google TTS key in `.env`, and
  optionally machine-specific tool paths in `.env.local` (working, this workspace).

## Contents

- `.env` — `GOOGLE_TTS_API_KEY=...` (tracked in git by explicit owner decision 2027-01-01; never print the key in
  logs/docs or copy it elsewhere).
- `.env.local` — optional, git-ignored machine-specific overrides such as `FFMPEG_BIN=/path/to/ffmpeg` and
  `FFPROBE_BIN=/path/to/ffprobe`. `_tools/runlib.py` reads it after `.env`; see `../_shared/tooling.md`.
- [`questionnaire.md`](questionnaire.md) — filled factory decisions; per-run parameters live in
  `run/<id>/run.json`, not here.

## Process

1. If the key changes, update `.env` only.
2. If a tool path is needed on this machine, add `FFMPEG_BIN=...` (absolute path) to `.env.local`; do not
   commit it. Prefer installing ffmpeg on `PATH`.
3. If a standing preference changes, edit [`questionnaire.md`](questionnaire.md) and the matching rule in
   `../_shared/video-rules.md` (one home per fact: rules live in `video-rules.md`, questionnaire records the
   decision). If only a run's parameter changes, edit that run's `run.json`.

## Check

`python -I _tools/tts_quota.py --run <id>` reports `key valid ✓`, available voices for the run's language and a
working synthesis probe; `python -I _tools/runlib.py --ffmpeg` resolves ffmpeg. A script check writes
`check.md` in this folder: first line `pass` (or `fail: <why>`).
