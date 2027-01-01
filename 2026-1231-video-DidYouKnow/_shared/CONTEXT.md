# _shared — the factory

One job: hold the stable rules and reference that every run reads; no run-specific output lives here.

| File | What it holds |
|---|---|
| [`video-rules.md`](video-rules.md) | standing rules: 100% code-drawn visuals, fact slide evidence, credits wording, audible music bed, preview-first rendering, verification defaults |
| [`tooling.md`](tooling.md) | vendored engines, project-only skills, portable ffmpeg resolution, renderer / numpy / git gotchas |

Run-specific facts (language, voice, speed, cuts, duration, output names, fact ledger, script) live in
`run/<id>/` (see [`../run/CONTEXT.md`](../run/CONTEXT.md)); never restate them here.

Do NOT load this whole folder per stage: each contract names the one or two files it needs.

## Check

`python -I _tools/links.py . --skip tools` passes; no `*.mp4`/`*.wav` product artifacts live in `_shared/`.
