# 01_script — script, voice, timeline, subtitles

One job: turn the authored script into the timed narration, cue list and subtitles.

## Inputs

- Working (this run): `script.json` (per-beat Vietnamese text, voice, speed, holds)
- Reference (every run): `../../_shared/video-rules.md` (language, TTS voice, 1.5× speed)
- Reference (every run): `../../_shared/sources.md` (fact ↔ source ledger every figure must trace to)
- Reference (every run): `../../setup/.env` (Google TTS key) and `../../setup/questionnaire.md`
- Reference (every run): `references/source/orig.en.vtt`, `references/source/orig.en-en.vtt` (original 2018 film
  subtitles for fact/style reference; `references/source/orig.mp4` is kept locally, git-ignored)

Do NOT load: other stages' outputs, `tools/`, the whole `_shared/` folder, QA stills.

## Process

1. Confirm the key and quota: `python _tools/tts_quota.py` (expects `setup/.env`; 40 vi-VN voices, valid probe).
2. Edit `script.json` — Vietnamese copy per beat, voice `vi-VN-Chirp3-HD-Callirrhoe` (fallbacks in file), `speed` 1.5.
   Any changed number must already be sourced in `../../_shared/sources.md`.
3. Run `python _tools/tts.py` → writes `output/timeline.json`, `output/voice.wav`,
   `output/did-you-know-2026.vi.srt`, updates `output/tts_usage.json`; clips cache in `cache/voice/`
   (delete one `cache/voice/<ID>.*` pair to force a beat to re-synthesize).
4. Run `python _tools/make_events.py` → `output/events.json`.
5. Run `python _tools/sync_timeline.py` → copies the timeline beside both render cuts.

## Outputs

- `output/timeline.json` — beat/word timings on the natural-speed clock (≈279.6 s)
- `output/voice.wav` — narration, 48 kHz (git-ignored)
- `output/events.json` — whoosh/stamp cue list derived from the timeline
- `output/did-you-know-2026.vi.srt` — subtitles already scaled to the 1.5× final video
- `output/tts_usage.json` — character ledger

## Check

A person reads `output/did-you-know-2026.vi.srt` against `script.json` and confirms every figure traces to
`../../_shared/sources.md`; `python _tools/tts_quota.py` reports the key valid and the ledger row matches the run.
Write `output/check.md` — first line `pass` (or `fail: <why>`), then the date and what was checked. Only a `pass`
lets `02_audio` start.
