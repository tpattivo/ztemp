# Factory questionnaire — filled

The answers configure the factory once; rules derived from them live in
[`../_shared/video-rules.md`](../_shared/video-rules.md) and [`../_shared/sources.md`](../_shared/sources.md).

| Question | Answer |
|---|---|
| What is the repeating unit of work? | A render run of **Bạn Có Biết? 2026** from one script/timeline: script & voice → audio → render both cuts → deliver at 1.5×. |
| What language is the film? | Vietnamese (narration and all on-screen copy); Northern Vietnamese accent. |
| Which voice? | Google Cloud TTS `vi-VN-Chirp3-HD-Callirrhoe`; fallback `vi-VN-Neural2-A`, then edge-tts `vi-VN-HoaiMyNeural`. Key in `setup/.env` (`GOOGLE_TTS_API_KEY`). |
| What playback speed? | **1.5×** final; timeline stored on the natural-speed clock. |
| What music? | Procedural 120 BPM BGM (Am–F–C–G: pad, arp, bass, kick, hat, clap) mixed at `--bgm-gain 0.62 --duck-db -6.5`; vintage cut adds paper foley. |
| What cuts? | **main** (bold paper/dark alternation, red `#D62B1F`) and **Vintage Engraving Collage** (old paper, copperplate engravings, ransom/typewriter slips). Both share script, timeline, facts, sources. |
| What leaves the workspace? | `out/ban-co-biet-2026-vi.mp4`, `out/ban-co-biet-2026-vi-vintage-collage.mp4`, `out/poster.jpg`, `out/poster-vintage-collage.jpg`; subtitles `stages/01_script/output/did-you-know-2026.vi.srt`. |
| Where do facts and figures come from? | Public sources in [`../_shared/sources.md`](../_shared/sources.md); every fact slide displays its source in the footer strip. |
| What "done" looks like? | 1920×1080, 30 fps, ~3:06, H.264 + AAC, ≈−14 LUFS / ≤−1 dBTP; preview-first checked; credits line present; no "Lấy cảm hứng từ". |
| Who else touches this? | Evotek party organisers (consume the MP4s/posters); agents (read `AGENTS.md` → stage contracts). |
| Preview-first decision (2027-01-01) | Render a 480p preview (`--scale 0.444 --fps 12`) first; render 1080p only after it passes. |
| Media & key decisions (2027-01-01) | `*.mp4` git-ignored (deliverables on disk only); `.env` tracked in git at `setup/.env`; skills project-only in `.agents/skills/`, engines vendored under `tools/`. |
| Restructure decision (2027-01-01) | ICM Pipeline layout applied via `icm-architect`; `out/`, `tools/`, `.agents/skills/` kept at root on purpose (see `../CONTEXT.md`). |
