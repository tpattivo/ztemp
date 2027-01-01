pass
2027-01-01 — restructured paths verified: `node _tools/snap.mjs --run 261231-vi-1p5x-main-vintage --frac 0.72`
(18 stills → `run/261231-vi-1p5x-main-vintage/03_render/qa/`) and
`node _tools/snap-vintage.mjs --run 261231-vi-1p5x-main-vintage --frac 0.8` (18 stills → `qa-vintage/`) both
render both cuts; smoke 480p renders (`--fps 1 --scale 0.444 --duration 1`) from `references/main/index.html` and
`references/vintage-collage/index.html` both succeed at 852×480. Existing 1080p finals in
`run/261231-vi-1p5x-main-vintage/out/` were rendered from the same timeline (sha1 28103df3f70d) before the
restructure; full 480p previews must be re-watched after any visual/script change (preview-first rule).
