# Video rules — standing preferences (do not regress)

## Project & deliverables

- Vietnamese ~3-minute "Did You Know? 2026" motion-graphics film for the Evotek New Year Party.
- Two cuts from one script/timeline/sources:
  - **main:** `out/ban-co-biet-2026-vi.mp4` (render page `stages/03_render/references/main/index.html`)
  - **Vintage Engraving Collage variant:** `out/ban-co-biet-2026-vi-vintage-collage.mp4`
    (`stages/03_render/references/vintage-collage/index.html`, sprites baked by its `bake.py`)
- Deliverable specs: 1920×1080, 30 fps, ~3:06 (186.4 s) at **1.5×**, H.264 + AAC, faststart.
- All visuals are drawn **100% in code** (Canvas 2D; procedural sprites in `bake.py`), no stock footage, no
  AI-generated images/video, no scanned public-domain art.

## Language, voice, speed

- **Language:** Vietnamese for narration and all on-screen copy.
- **TTS:** Google Cloud Text-to-Speech, Northern Vietnamese accent. Voice `vi-VN-Chirp3-HD-Callirrhoe`
  (fallback `vi-VN-Neural2-A`, then edge-tts `vi-VN-HoaiMyNeural`). The API key lives in `setup/.env` as
  `GOOGLE_TTS_API_KEY`; by explicit owner decision (2027-01-01) `.env` is tracked in git, not git-ignored — still
  never print the key in logs/docs or copy it elsewhere. Check key/quota with `python _tools/tts_quota.py`.
- **Playback speed:** final video is delivered at **1.5×** (`stages/01_script/script.json` → `"speed": 1.5`).
  `timeline.json` is stored on the natural-speed clock used by the renderer; the final `setpts=PTS/1.5` (+
  `atempo=1.5` for natural-clock audio) produces the sped-up MP4; the SRT is already scaled to the 1.5× video.

## Music & sound

- A distinctive background music bed must stay audible under the narration (`_tools/music.py` → 120 BPM
  procedural BGM, mixed at `--bgm-gain 0.62 --duck-db -6.5`, i.e. only ~−6.5 dB ducking; never drop it back to an
  inaudible bed). Always pass `--voice-offset 0` to `mix_master.py` — `voice.wav` is aligned to the timeline.
- Vintage cut: reuses the main cut's narration + music master (extracted to `base_main.wav`) plus a procedural
  paper-foley layer (`_tools/foley_vintage.py`, mixed at volume 0.94 base / 0.34 foley, limiter 0.87, measured
  −14.6 LUFS / −1.8 dBTP before AAC).

## Facts, sources, credits

- **Sources on screen:** every slide showing a fact, figure, statistic or study **must** display its source
  (report/study name + URL or domain) in the footer strip (`SOURCE` map + `drawFooter` in both cut `index.html`s).
  Keep the `SOURCE` maps in both cuts in sync and update [`sources.md`](sources.md) whenever a number changes.
- **No fact slide without evidence:** new stats need a traceable public source; mark estimates as estimates.
- **Credits wording:** do **not** include "Lấy cảm hứng từ …" / "inspired by …". Keep the line
  "Làm mới cho năm 2026 bởi Evotek · Lời bình tiếng Việt, hình ảnh vẽ 100% bằng code".
- The credits slide also lists the six source lines from `sources.md`.

## Style

- **Main cut:** light warm-paper background alternating with near-black scenes, signal red `#D62B1F` accents,
  oversized bold typography, counters/bar/donut motion, red cut-sweep between beats; source footer band clean and
  readable on both backgrounds.
- **Vintage Engraving Collage (`lemo-opuscar` style `vintage-collage`):** old paper `#ECDFC2`, card `#F6EEDB`,
  ink `#221C17`, ochre `#C65F3A`, teal `#2F7F7A`, mustard `#E1AB3B`; torn colour sheets, engraved cut-outs with a
  thin torn white margin, paper cut edges + two-height shadows + paper back, cut-out motion on twos, smooth
  rostrum camera, paper-seam beat wipes, ransom letters, typewriter slips, engraved data bars/rings/curves.
  No scans, no AI art. Treatment: `stages/03_render/references/vintage-collage/TREATMENT.md`.

## Preview-first rendering (mandatory)

- **Never start a full-resolution render before a 480p preview has been checked.** Cheapest check first:
  `node _tools/snap.mjs --frac 0.72` / `node _tools/snap-vintage.mjs --frac 0.8` (stills per beat), then the 480p
  preview, then only the 1080p master.
- **480p preview** (`852×480`): render the same page/timeline with `--scale 0.444 --fps 12` (natural clock, then
  `setpts=PTS/1.5` → 18 fps) into `stages/03_render/output/preview/`; encode `-preset veryfast -crf 27
  -pix_fmt yuv420p` with the audio (for natural-clock audio also `atempo=1.5`; for the vintage cut use
  `audio_vintage_mix.wav`, already 1.5×). Exact commands: `stages/03_render/CONTEXT.md`.
- **Why it is safe:** the timeline is resolution-independent and the page always lays out at 1920×1080; `--scale`
  only changes the output raster and `--fps` only changes capture density. Every pose/timing is computed from `t`,
  so preview and 1080p master have identical timing, copy and layout.
- **Only when the preview looks right** (no text overflow/overlap, source footer legible, sync on the narration,
  transitions clean) render the full `--scale 1 --fps 20` master (→ 30 fps at 1.5×, CRF 19). Fix wrong beats at
  preview speed, not by throwing another long 1080p render at it.

## Verification defaults

- QA stills reviewed per beat; 480p preview watched end to end; final MP4 probed (1920×1080, 30 fps, ~186.4 s,
  H.264 + AAC) and loudness measured ≈−14 LUFS integrated, true peak ≤ −1 dBTP.
- `git status` must never include `*.mp4` (git-ignored), generated stage `output/` media, or `stages/01_script/cache/`.
