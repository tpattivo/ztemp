# TREATMENT — Bạn Có Biết? 2026 · Vintage Engraving Collage

Style: `vintage-collage` (Vintage Engraving Collage / 复古版画拼贴) from the Lemo-Opuscar library
(`tools/lemo-opuscar/styles/vintage-collage/STYLE.md`). Same Vietnamese narration, script and timeline as the
main cut (`stages/03_render/references/main/index.html`); this is a visual re-cut, not a new story.

## Why this style fits

The film is a cabinet of statistics about a changing world — a ledger of numbers (1.000 → 20 tỷ → 73% …).
Engraved cut-outs, torn flat colour sheets and typewriter slips are the language of an old ledger and a
magazine table: every figure can arrive as a paper plate, every chart as an engraved bar whose lines swell
with the value, every word as a slip of paper slapped down. It keeps the fact-forward, source-footer
discipline of the main film while changing the material completely: warm paper, copperplate hatching, ochre /
teal / mustard, paper shadows and hinges instead of flat vector UI.

## Three candidate structures and the choice

1. **The ledger of the decade** — the whole film sits on one giant paper table; each beat is a new page laid
   on top of the last, with a torn seam wipe carrying the viewer along. *Chosen.* It matches the script's
   18-beat, fact-per-beat rhythm, lets every beat have its own collage (assemble → data engraving → slip
   copy) and lets the camera roam the table (push, pull, pan, rise) without ever leaving the paper.
2. **An object's voyage** — follow a single engraved object (a clock, a chip) through the beats. Rejected:
   the script ranges across devices, jobs, energy and Waymo; one object would misrepresent the facts.
3. **A typographic bulletin** — ransom titles and typed slips only, minimal imagery. Rejected: the film's
   numbers need charts, and the style's own native move — the data engraving — would go unused.

## Treatment

- **Material:** old-paper table; torn flat sheets in teal, ochre, mustard, cream and ink black; ink-black
  torn sheets alternate with light paper beats to keep the main film's light/dark rhythm. Every cut-out is a
  procedurally generated engraving (parallel swelling lines + cross-hatch) on cream card with a thin torn
  margin, a cut-edge copy, two pre-blurred shadows from a top-left light and a paper back for flips.
- **Motion:** cut-out animation on twos (12 drawings/s). Pieces slide in with overshoot and settle, drop and
  bounce, slap down in two drawings; moving pieces carry hand jitter. Camera moves smoothly every frame.
  State changes are substitutions (new slip/plate), never morphs; no opacity fades between pieces.
- **Native moves used:** *assemble* (title, each beat's torn sheets and plates), *ransom and typewriter*
  (title, key phrases, credits), *data engraving* (bars, rings, curves with ochre wash + hatch + double-rule
  axes), *turn the sheet* (paper back on slaps/flips), *through the hole / seam wipe* (paper seam sweeping
  across every beat boundary).
- **Type:** Playfair Display (OFL, Vietnamese) for letterpress headings and numerals; IBM Plex Mono (OFL,
  Vietnamese) for typewriter slips, labels and source footers. All type sits on its own torn paper slip.
- **Sound:** the main cut's narration and procedural score master are reused (same Vietnamese voice, same
  1.5× clock); a new procedural paper-foley layer (`_tools/foley_vintage.py`) adds seam slides, pats/slaps under
  ransom letters and dropped plates, confetti flutter and the seal thump.
- **Sources:** unchanged — every fact slide keeps its source in the footer strip (`SOURCE` map identical to
  the main cut (`stages/03_render/references/main/index.html`)); credits keep the line "Làm mới cho năm 2026 bởi Evotek · Lời bình tiếng Việt, hình ảnh
  vẽ 100% bằng code". No "Lấy cảm hứng từ" line.
- **Everything is drawn by code:** no public-domain scans, no stock images, no AI images. The "found prints"
  are computed engravings baked by `bake.py` (numpy + Pillow), matching the project rule that visuals are
  100% code-drawn.
- **Opening / ending:** opening = empty paper table filling with torn sheets and ransom letters; ending =
  titles on paper plates, credits slips typed in, and a last seal pressed onto the collage.
