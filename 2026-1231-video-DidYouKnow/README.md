# Bạn Có Biết? 2026 — Evotek New Year Party

Video đồ họa chuyển động tiếng Việt cho tiệc cuối năm Evotek: **"Bạn Có Biết? 2026"** — bản cập nhật cho năm 2026
của dòng video *Did You Know? (Shift Happens)*. Hai bản dùng chung một kịch bản, timeline, lời bình và nguồn số liệu:

- **Bản chính (main):** `out/ban-co-biet-2026-vi.mp4` — nền giấy ấm / cảnh tối xen kẽ, đỏ tín hiệu `#D62B1F`,
  chữ lớn, bộ đếm/biểu đồ, vệt cắt đỏ giữa các beat.
- **Bản Vintage Engraving Collage:** `out/ban-co-biet-2026-vi-vintage-collage.mp4` — giấy cũ, giấy xé, bản khắc
  copperplate, thư từ tống tiền (ransom), phiếu máy đánh chữ, data engraving; dựng bằng skill `lemo-opuscar`
  style `vintage-collage`. Hướng xử lý:
  [`stages/03_render/references/vintage-collage/TREATMENT.md`](stages/03_render/references/vintage-collage/TREATMENT.md).

Cả hai bản: 1920×1080, 30 fps, H.264 + AAC, **~3:06** (tốc độ 1,5×), hình ảnh vẽ **100% bằng code** (không video/ảnh
AI, không tư liệu/scan stock).

| Tài sản | Đường dẫn |
| :--- | :--- |
| Video bản chính | `out/ban-co-biet-2026-vi.mp4` (git-ignore) |
| Video bản collage | `out/ban-co-biet-2026-vi-vintage-collage.mp4` (git-ignore) |
| Áp phích | `out/poster.jpg`, `out/poster-vintage-collage.jpg` |
| Phụ đề | [`stages/01_script/output/did-you-know-2026.vi.srt`](stages/01_script/output/did-you-know-2026.vi.srt) (đã nhân 1/1,5; dùng cho cả hai bản) |
| Nguồn số liệu | [`_shared/sources.md`](_shared/sources.md) |
| Quy tắc & sở thích video | [`_shared/video-rules.md`](_shared/video-rules.md) |
| Công cụ, engine, gotchas | [`_shared/tooling.md`](_shared/tooling.md) |
| Cấu hình (khóa Google TTS) | `setup/.env`, [`setup/questionnaire.md`](setup/questionnaire.md) |

## Workspace kiểu ICM

Thư mục là kiến trúc agent: **entry file** [`AGENTS.md`](AGENTS.md) (định tuyến, không chứa nội dung) →
**pipeline** [`CONTEXT.md`](CONTEXT.md) → **contract từng bước** trong `stages/NN_*/CONTEXT.md`. Factory (luật,
nguồn, công cụ: `_shared/`, `setup/`, `tools/`, `.agents/skills/`) tách khỏi product (output từng bước + `out/`).

```
stages/
  01_script/    script.json → output/ {timeline.json, voice.wav, events.json, SRT, tts_usage.json}
  02_audio/     output/ {music.wav, foley.wav, mix.wav, base_main.wav, audio_vintage_mix.wav}
  03_render/    references/main/, references/vintage-collage/
                → output/ {preview/, main.raw.mp4, vintage.raw.mp4, qa/, qa-vintage/}
  04_deliver/   → out/*.mp4 (git-ignore), out/poster*.jpg, check.md
_shared/        video-rules.md · sources.md · tooling.md
_tools/         tts.py · tts_quota.py · make_events.py · sync_timeline.py · music.py · foley_vintage.py
                snap.mjs · snap-vintage.mjs · links.py · index.py
setup/          CONTEXT.md · questionnaire.md · .env
out/            delivery shelf (video git-ignore + poster); giữ ở root cho link ổn định
tools/, .agents/skills/  engine & skill vendor/project-only (xem _shared/tooling.md)
```

## Pipeline

| Bước | Việc | Contract | Check |
| :--- | :--- | :--- | :--- |
| 01 | sửa `script.json`, TTS → timeline/voice/events/SRT | [`stages/01_script/CONTEXT.md`](stages/01_script/CONTEXT.md) | SRT + nguồn + key hợp lệ |
| 02 | nhạc nền, foley, mix main + mix vintage | [`stages/02_audio/CONTEXT.md`](stages/02_audio/CONTEXT.md) | nghe thử + loudness −14 LUFS / TP ≤ −1 dBTP |
| 03 | QA stills → **preview 480p** → render 1080p | [`stages/03_render/CONTEXT.md`](stages/03_render/CONTEXT.md) | xem preview trước khi render 1080p |
| 04 | tăng tốc 1,5×, mux, poster, kiểm tra cuối | [`stages/04_deliver/CONTEXT.md`](stages/04_deliver/CONTEXT.md) | ffprobe + loudness + xem đầu/cuối |

**Quy tắc preview-first (bắt buộc)** và toàn bộ quy tắc video (ngôn ngữ, giọng đọc, tốc độ 1,5×, nhạc, nguồn trên
màn hình, câu chữ credit, style hai bản): [`_shared/video-rules.md`](_shared/video-rules.md). Tóm tắt: render và xem
**480p preview** trước, chỉ render 1080p khi preview đạt; `*.mp4` bị git-ignore; `.env` được track tại `setup/.env`
theo quyết định của chủ dự án.
