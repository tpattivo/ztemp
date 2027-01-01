# _shared — the factory

One job: hold the stable rules and reference that every run reads; no run-specific output lives here.

| File | What it holds |
|---|---|
| [`video-rules.md`](video-rules.md) | language, TTS, speed, music, on-screen sources, credits wording, style rules, preview-first rendering rule |
| [`sources.md`](sources.md) | fact ↔ public source ledger for every number on screen (also used by the credits slide) |
| [`tooling.md`](tooling.md) | vendored engines, project-only skills, ffmpeg / numpy / renderer gotchas |

Do NOT load this whole folder per stage: each contract names the one or two files it needs.

## Check

`python -I _tools/links.py . --skip tools` passes; no `*.mp4`/`*.wav` product artifacts live in `_shared/`.
