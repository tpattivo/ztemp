# Bạn Có Biết? 2026 — Vintage Engraving Collage cut

A style variant of the main film, built with the `lemo-opuscar` skill (`vintage-collage` style, library
vendored at `tools/lemo-opuscar`). Same Vietnamese narration/script/timeline and sources; all visuals are
still 100% drawn in code.

- **Deliverable:** `out/ban-co-biet-2026-vi-vintage-collage.mp4` — 1920×1080, 30 fps, ~3:06 (1.5×),
  H.264 + AAC.
- **Poster:** `out/poster-vintage-collage.jpg`
- **Subtitles:** `out/did-you-know-2026.vi.srt` (unchanged — same narration/timing)
- **Treatment:** [`TREATMENT.md`](TREATMENT.md)

## Files

| File | Role |
| :--- | :--- |
| `bake.py` | Procedural sprite bake (numpy + Pillow, no scipy): old-paper table, torn colour sheets, `found print` cut-outs with copperplate swelling-line engraving, hatch tile. → `parts/*.png` + `parts/manifest.json` |
| `index.html` | Canvas 2D collage engine: paper physics (cut edge, two shadows, paper back), torn slips, ransom letters, typewriter, data engravings (bars/ring/curve), 18 scenes, rostrum camera, seam-wipe transitions, per-slide source footer |
| `parts/` | Baked sprites + manifest (regenerate with `python film-vintage-collage/bake.py`) |
| `fonts/` | Playfair Display + IBM Plex Mono (OFL, Vietnamese subsets) with license texts |
| `timeline.json` | Copy of `film/timeline.json` (natural clock, 279.608 s) |

## Run

```bash
python film-vintage-collage/bake.py          # only if parts/ is missing or bake.py changed
node build/snap-vintage.mjs --frac 0.8       # QA stills → out/qa-vintage/
python build/foley_vintage.py                # paper foley → out/vintage/foley.wav (numpy only)

# silent master at natural speed, 20 fps (needs ffmpeg on PATH)
node tools/explainer-video/core/render/render-video.mjs film-vintage-collage/index.html \
  --aspect 16:9 --fps 20 --duration 279.608 --out out/vintage/raw.mp4

# 1.5× speed → 30 fps, mux the existing 1.5× audio master + foley layer
FF="C:/Program Files/File Converter/ffmpeg.exe"   # any ffmpeg 7+ works
"$FF" -y -i out/ban-co-biet-2026-vi.mp4 -vn -ac 2 -ar 48000 out/vintage/base.wav
"$FF" -y -i out/vintage/base.wav -i out/vintage/foley.wav \
  -filter_complex "[0:a]volume=0.94[a];[1:a]volume=0.34[f];[a][f]amix=inputs=2:duration=first:normalize=0,alimiter=limit=0.87:level=false" \
  out/vintage/audio_mix.wav
"$FF" -y -i out/vintage/raw.mp4 -i out/vintage/audio_mix.wav \
  -filter_complex "[0:v]setpts=PTS/1.5,fps=30,noise=alls=3:allf=t+u[v]" -map "[v]" -map 1:a \
  -c:v libx264 -preset medium -crf 19 -pix_fmt yuv420p -c:a aac -b:a 192k -movflags +faststart \
  -shortest out/ban-co-biet-2026-vi-vintage-collage.mp4
```

Notes

- The vintage cut reuses the main cut's narration + music master (same script/timeline/voice); a procedural
  paper-foley layer is added (`out/vintage/audio_mix.wav`, measured −14.6 LUFS, −1.8 dBTP before the AAC
  encode). With `GOOGLE_TTS_API_KEY` now in `.env`, `python build/tts.py` can regenerate the voice if needed.
- `parts/` and the final MP4 are tracked; scratch audio (`out/vintage/*.wav`, `raw.mp4`) and QA frames are
  git-ignored.
- The main film (`film/index.html`, `out/ban-co-biet-2026-vi.mp4`) is untouched.
