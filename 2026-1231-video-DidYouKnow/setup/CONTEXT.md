# setup — one-time factory configuration

One job: hold the machine-level configuration every stage reads, configured once and reused every run.

## Inputs

- Owner-provided: answers in [`questionnaire.md`](questionnaire.md) and the Google TTS key in `.env` (working, this workspace).

## Contents

- `.env` — `GOOGLE_TTS_API_KEY=...` (tracked in git by explicit owner decision 2027-01-01; never print the key in
  logs/docs or copy it elsewhere).
- [`questionnaire.md`](questionnaire.md) — the filled answers: language, voice, speed, music, cuts, deliverables.

## Process

1. If the key changes, update `.env` only.
2. If a standing preference changes, edit [`questionnaire.md`](questionnaire.md) and the matching rule in
   `../_shared/video-rules.md` (one home per fact: the rule lives in `video-rules.md`, questionnaire records the
   decision).

## Check

`python _tools/tts_quota.py` reports `key valid ✓`, 40 Vietnamese voices and a working synthesis probe. A script
check writes `check.md` in this folder: first line `pass` (or `fail: <why>`).
