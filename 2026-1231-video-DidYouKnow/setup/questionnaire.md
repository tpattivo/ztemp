# Factory questionnaire — filled

The answers here configure the factory once (machine/tooling decisions). Standing film rules live in
[`../_shared/video-rules.md`](../_shared/video-rules.md). Everything that changes from run to run —
language, voice/accent, TTS engine, speed, target duration, cuts, music levels, output specs, deliverable
names - lives only in each run's `run/<id>/run.json` (see [`../run/CONTEXT.md`](../run/CONTEXT.md) and the
skeleton in [`../_templates/run/run.json`](../_templates/run/run.json)).

| Question | Answer |
|---|---|
| What is the repeating unit of work? | One **run** = a folder `run/<YYMMDD-short-desc>/` executing the pipeline `01_script → 02_audio → 03_render → 04_deliver` from its own `run.json` + `script.json` + `sources.md`. Multiple runs/versions coexist. |
| What stays the same every run? | Standing rules in [`../_shared/video-rules.md`](../_shared/video-rules.md): visuals 100% code-drawn; every fact slide shows its source; credit wording (no "Lấy cảm hứng từ"); music bed audible; preview-first rendering; stage contracts + cut references under `stages/`. |
| What changes per run? | Parameters in `run/<id>/run.json`: language, voice/accent, TTS engine, playback speed, target duration, chosen cuts, music mix levels, output width/height/fps, preview settings, subtitle and deliverable names. Script copy and fact ledger are per-run files too (`script.json`, `sources.md`). |
| Where does the TTS key live? | Tracked `setup/.env` (`GOOGLE_TTS_API_KEY`); never print it in logs/docs. Machine tool paths (optional `FFMPEG_BIN`) go in untracked `setup/.env.local`. |
| Where do facts and figures come from? | Each run's ledger `run/<id>/sources.md`; every fact slide displays its source. |
| What "done" looks like? | Stage checks pass in order; final MP4s/posters in `run/<id>/out/` meet `run.json` output specs, H.264 + AAC, ≈−14 LUFS / ≤−1 dBTP; preview-first checked; credits rule respected. |
| Who else touches this? | Evotek party organisers (consume the MP4s/posters); agents (read `AGENTS.md` → `run/CONTEXT.md` → stage contracts). |
| Preview-first decision (2027-01-01, clarified 2027-01-01) | Every render outputs a 480p preview (settings from `run.json` `preview`) for a **human** to review; the pass stops there. Full resolution (1080p) is rendered only when the human explicitly says so after watching the preview — an agent cannot approve it itself. |
| Media & key decisions (2027-01-01) | `*.mp4` git-ignored; `.env` tracked at `setup/.env`; `.env.local` ignored; skills project-only in `.agents/skills/`, engines vendored under `tools/`. |
| Restructure decision (2027-01-01) | ICM Pipeline + per-run shelf: `stages/` holds factory contracts, `run/` holds products, `tools/` and `.agents/skills/` stay at root on purpose (see `../CONTEXT.md`). |
