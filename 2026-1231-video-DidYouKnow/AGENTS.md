# AGENTS.md — Bạn Có Biết? 2026 (Evotek New Year Party)

Project rules and standing preferences for this repo. Any coding agent working here (ZCode, Claude Code,
Codex, Cursor, …) should follow these.

## Project

Vietnamese ~3-minute "Did You Know? 2026" motion-graphics video for the Evotek New Year Party.
Deliverables: `out/ban-co-biet-2026-vi.mp4` (main cut, `film/index.html`) and the style variant
`out/ban-co-biet-2026-vi-vintage-collage.mp4` (Vintage Engraving Collage, `film-vintage-collage/index.html`
+ procedural sprites baked by `film-vintage-collage/bake.py`, same script/timeline/sources/audio master).
All visuals are drawn 100% in code (Canvas 2D, procedural sprites); no stock footage, no AI-generated images/video.

## Agent skills — project-only, universal path

- Skills live **only** in this repo at `.agents/skills/` (cross-agent convention, also discovered by ZCode).
  Do **not** install skills to `~/.zcode/skills`, `~/.agents/skills`, `~/.claude/...` or other global locations.
- Installed packs: `rea-video`, `explainer-video`, plus motion-skills (`animated-infographic`,
  `animation-principles`, `chart-animation`, `javascript-animation`, `motion-art-direction`, `remotion-video`),
  and `lemo-opuscar` (<https://github.com/lemomo-ai/lemo-opuscar>).
- Their engines are vendored under `tools/` (`tools/explainer-video`, `tools/rea-video`, `tools/motion-skills`,
  `tools/lemo-opuscar`).
- `lemo-opuscar`'s library is vendored at `tools/lemo-opuscar` (lean copy: guides, `core/`, `styles/*/STYLE.md`,
  and the `vintage-collage` demo; no `.git`, `styleboard`, or other demos/poster images). Point the skill at it with
  `LEMO_OPUSCAR_HOME="$PWD/tools/lemo-opuscar"` — never let `setup.sh` clone into `~/lemo-opuscar`.
- When adding a new skill, vendor it under `tools/` and copy the skill folder into `.agents/skills/`.

## Video preferences (do not regress these)

- **Language:** Vietnamese. Narration and all on-screen copy in Vietnamese.
- **TTS:** Google Cloud Text-to-Speech, Northern Vietnamese accent.
  Voice: `vi-VN-Chirp3-HD-Callirrhoe` (fallback `vi-VN-Neural2-A`, then edge-tts `vi-VN-HoaiMyNeural`).
  The API key lives in the project `.env` as `GOOGLE_TTS_API_KEY` — `.env` is git-ignored, never commit or print it.
  Check key/quota with `python build/tts_quota.py`.
- **Playback speed:** final video is delivered at **1.5×** (`film/script.json` → `"speed": 1.5`).
  `film/timeline.json` is stored on the natural-speed clock used by the renderer; the final
  `setpts=PTS/1.5` + `atempo=1.5` step (see README) produces the sped-up MP4, and the SRT is already scaled.
- **Music:** a distinctive background music bed must be audible under the narration
  (`build/music.py` → `out/music.wav`, mixed at `--bgm-gain 0.62 --duck-db -6.5`, i.e. ~-6.5 dB ducking only).
  Do not drop it back to an inaudible bed.
- **Sources on screen:** every slide that shows a fact, figure, statistic, or study **must** display its source
  (report/study name + URL or domain) in the footer strip (`SOURCE` map + `drawFooter` in `film/index.html`).
  Update `SOURCE` and `SOURCES.md` whenever a number is added or changed.
- **Credits wording:** do **not** include the line "Lấy cảm hứng từ …" / "inspired by …".
  Keep the line "Làm mới cho năm 2026 bởi Evotek · Lời bình tiếng Việt, hình ảnh vẽ 100% bằng code"
  (and the equivalents that state the visuals are 100% code-drawn).
- **No fact slide without evidence:** new stats need a traceable public source; mark estimates as estimates.
- **Style:** light warm-paper background alternating with near-black scenes, signal red `#D62B1F` accents,
  oversized bold typography, counters/bar/donut motion, red cut-sweep between beats. Keep the source footer band
  clean and readable on both backgrounds.

## Pipeline quick reference

```bash
python build/tts.py                # Google TTS per beat + estimate word times -> timeline.json, voice.wav, SRT (scaled 1.5x)
python build/music.py              # 120 BPM procedural BGM -> out/music.wav (reads timeline.json)
python tools/explainer-video/core/audio/mix_master.py --duration <tl.duration> --bgm none \
  --bgm-file out/music.wav --bgm-gain 0.62 --duck-db -6.5 --voice out/voice.wav --voice-offset 0 \
  --events-json out/events.json --out out/mix.wav
node tools/explainer-video/core/render/render-video.mjs film/index.html --aspect 16:9 --fps 20 \
  --duration <tl.duration> --audio out/mix.wav --out out/ban-co-biet-2026-vi.raw.mp4
ffmpeg -y -i out/ban-co-biet-2026-vi.raw.mp4 -vf "setpts=PTS/1.5" -af "atempo=1.5" -r 30 \
  -c:v libx264 -preset medium -crf 19 -pix_fmt yuv420p -c:a aac -b:a 192k -movflags +faststart \
  out/ban-co-biet-2026-vi.mp4
```

Natural timeline duration is ≈279.6 s → final ≈186.4 s (3:06) at 30 fps.

Vintage Engraving Collage variant:

```bash
python film-vintage-collage/bake.py          # procedural sprites -> film-vintage-collage/parts/
python build/foley_vintage.py                # paper foley -> out/vintage/foley.wav
node tools/explainer-video/core/render/render-video.mjs film-vintage-collage/index.html \
  --aspect 16:9 --fps 20 --duration 279.608 --out out/vintage/raw.mp4   # needs ffmpeg on PATH
# mix foley onto the existing 1.5x audio master of out/ban-co-biet-2026-vi.mp4, then speed raw 1.5x and mux
# (exact ffmpeg commands in README.md → "Bản Vintage Engraving Collage")
```

QA stills for the variant: `node build/snap-vintage.mjs --frac 0.8` → `out/qa-vintage/`.

## Known gotchas

- `tools/explainer-video/core/audio/mix_master.py` is locally patched: fast `uniform_filter1d` ducking,
  `--bgm-file` and `--duck-db` options. Keep those patches if the vendored engine is ever re-cloned.
- edge-tts frequently returns WebSocket error 1006; Google TTS is primary and works reliably.
- Always pass `--voice-offset 0` to `mix_master.py` — `voice.wav` is already aligned to the timeline.
- Render at 20 fps and speed 1.5× so the final output lands on exact 30 fps.
- `film-vintage-collage/bake.py` and `build/foley_vintage.py` use only **numpy + Pillow** (the default Python 3.13
  here has no scipy); keep them scipy-free.
- `render-video.mjs` spawns bare `ffmpeg`, which is not on the default Git Bash PATH. On this machine ffmpeg 7.1 is at
  `C:/Program Files/File Converter/ffmpeg.exe` — prepend that folder to `PATH` (or use its absolute path for the
  final encode) when rendering.
- The lemo-opuscar library's own `.venv`/Chromium tier is not installed and not needed: the variant renders through
  `tools/explainer-video` (`npm install` done; uses system Chrome/Edge via `playwright-core`).
