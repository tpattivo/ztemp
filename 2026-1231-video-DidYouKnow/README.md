# Bạn Có Biết? 2026 — Evotek New Year Party

Video đồ họa chuyển động cho tiệc cuối năm Evotek: **"Bạn Có Biết? 2026"** — bản cập nhật cho năm 2026 của
dòng video *Did You Know? (Shift Happens)*.

## Phim hiện tại

Run đang làm: `run/270101-vi-1p25x-main-vintage/` — bản tiếng Việt, hai bản dựng `main` và `vintage-collage`.
Thông số của run (tốc độ, giọng đọc, cách phát âm "AI" → "Ây Ai", nhạc, tên file):
[`run/270101-vi-1p25x-main-vintage/run.json`](run/270101-vi-1p25x-main-vintage/run.json).

| Bản | Chỗ xem bản duyệt 480p | File 1080p (khi được yêu cầu render) |
| :--- | :--- | :--- |
| `main` | `run/270101-vi-1p25x-main-vintage/03_render/preview/main.preview.mp4` | `run/270101-vi-1p25x-main-vintage/out/ban-co-biet-2026-vi.mp4` |
| `vintage-collage` | `run/270101-vi-1p25x-main-vintage/03_render/preview/vintage.preview.mp4` | `run/270101-vi-1p25x-main-vintage/out/ban-co-biet-2026-vi-vintage-collage.mp4` |

- **Duyệt phim:** xem hai bản 480p ở trên, ghi chú cần sửa (nếu có), rồi báo "ok, render 1080p" — bản
  1080p và poster (`out/poster.jpg`, `out/poster-vintage-collage.jpg`) chỉ được render sau khi bạn đồng ý.
- Phụ đề: `run/270101-vi-1p25x-main-vintage/01_script/did-you-know-2026.vi.srt`
- Kịch bản lời bình: [`run/270101-vi-1p25x-main-vintage/script.json`](run/270101-vi-1p25x-main-vintage/script.json)
- Nguồn mọi con số trên màn hình: [`run/270101-vi-1p25x-main-vintage/sources.md`](run/270101-vi-1p25x-main-vintage/sources.md)

Toàn bộ hình ảnh trong phim được vẽ 100% bằng code; mỗi slide số liệu đều ghi nguồn ngay trên slide. Quy tắc
nội dung và credit: [`_shared/video-rules.md`](_shared/video-rules.md).

## Dành cho người làm kỹ thuật / agent

Cách vận hành nhà máy (pipeline, contract từng bước, tool, cấu hình máy) nằm ở [`AGENTS.md`](AGENTS.md) và
[`CONTEXT.md`](CONTEXT.md) — README này chỉ để đọc cho người dùng.
