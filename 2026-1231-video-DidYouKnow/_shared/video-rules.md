# Video rules — standing preferences (do not regress)

One home for the rules that hold for **every run**. Run-specific parameters — language, voice/accent,
TTS engine, playback speed, target duration, cuts, music mix levels, output specs and deliverable names —
live only in `run/<id>/run.json`; contracts and scripts read them from there instead of restating them.

## Visuals & evidence

- All visuals are drawn **100% in code** (Canvas 2D; procedural sprites in `bake.py`), no stock footage,
  no AI-generated images/video, no scanned public-domain art.
- **Fact slide evidence (exists every run):** every slide showing a fact, figure, statistic or study
  **must** display its source (report/study name + URL or domain) on that slide. How and where the source
  is styled (footer band, slip, plate…) is a per-cut/run design choice, but the evidence itself is not
  optional. Every figure must trace to the run's fact ledger `run/<id>/sources.md`; new stats need a
  traceable public source and estimates must be marked as estimates.
- The fact ledger is the one home for fact ↔ source pairs. Cut `SOURCE` maps are runtime copies of it —
  keep them in sync whenever a number changes.

## Credits wording

- Do **not** include "Lấy cảm hứng từ …" / "inspired by …".
- Keep the credit line for the film: "Làm mới cho năm 2026 bởi Evotek · Lời bình tiếng Việt, hình ảnh vẽ
  100% bằng code" (in the credits scene of each cut; if a run changes language, the equivalent credit line
  is still a required rule, not a free-text slot).

## Sound

- A distinctive background music bed must stay audible under the narration. Mix levels (`bgm_gain`,
  `duck_db`) come from `run/<id>/run.json` `music`; never drop the bed to an inaudible level. Always pass
  `--voice-offset 0` to `mix_master.py` — `voice.wav` is aligned to the timeline.
- Paper/other foley layers for a cut are cut-specific (see the cut reference); their mix constants live in
  the `02_audio` contract.

## Preview-first rendering (mandatory)

- **Default stop is 480p.** Every render produces a 480p preview for a **human** to review; a person
  watches it, not an agent. `03_render` ends at the 480p previews + `check.md` (`pass` from the human
  review); do NOT render full-resolution raws or finals in the same pass.
- **1080p/full-resolution only on explicit human instruction** — e.g. the user says "render 1080p",
  "ok, final", "render bản full". A preview `pass` alone is NOT permission for the full master; an earlier
  approval does not carry over to a new run or a new render.
- Cheapest check first: QA stills per beat (`node _tools/snap.mjs --run "$RUN" --frac 0.72`, vintage
  equivalent), then the 480p preview, then (after human go-ahead) the full master.
- Preview raster/fps and final specs are computed from `run/<id>/run.json` by `_tools/runlib.py`
  (`--preview-scale`, `--preview-capture-fps`, `--preview-fps`, `--capture-fps`, `--speed`). Exact commands:
  `stages/03_render/CONTEXT.md`.
- **Why it is safe:** the timeline is resolution-independent and the page always lays out at its base
  size; `--scale` only changes the output raster and `--fps` only changes capture density. Every pose/timing
  is computed from `t`, so preview and full master have identical timing, copy and layout.
- **Only when the human has reviewed the preview and explicitly asked for the full resolution** render the
  full master. Fix wrong beats at preview speed, not by throwing another long 1080p render at it.

## Verification defaults

- QA stills reviewed per beat; 480p preview watched end to end; final MP4 probed against `run.json` output
  specs (`width`×`height`, `fps`, target duration in `target_duration_s`, H.264 + AAC); loudness measured
  ≈ −14 LUFS integrated, true peak ≤ −1 dBTP.
- Final probe commands and check verdicts live in `stages/04_deliver/CONTEXT.md` and each run's stage
  `check.md`. `git status` must never include `*.mp4`, generated `*.wav`, caches or QA stills.

## Cut styles

Cut references are the one home for visual style: `stages/03_render/references/main/` and
`stages/03_render/references/vintage-collage/` (`TREATMENT.md` describes the vintage treatment). A run
selects its cuts via `run/<id>/run.json` `cuts`; add a new cut by adding its reference folder.
