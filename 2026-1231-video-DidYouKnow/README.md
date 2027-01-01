# Bạn Có Biết? 2026 — Evotek New Year Party

Video đồ họa chuyển động cho tiệc cuối năm Evotek: **"Bạn Có Biết? 2026"** — bản cập nhật cho năm 2026 của
dòng video *Did You Know? (Shift Happens)*. Repo là một **nhà máy** (luật + quy trình + công cụ) và mỗi
**run** dưới `run/<YYMMDD-mô-tả-ngắn>/` là một phiên bản phim độc lập: ngôn ngữ, giọng đọc, tốc độ, thời lượng,
bản dựng, nhạc, tên file đều khai báo trong `run/<id>/run.json`.

Run hiện có: **`run/261231-vi-1p5x-main-vintage/`** (tham số: xem
[`run.json`](run/261231-vi-1p5x-main-vintage/run.json); thể loại từng bản trong `stages/03_render/references/<cut>/`).

| Tài sản | Đường dẫn |
| :--- | :--- |
| Video, áp phích (tên file theo `run.json`) | `run/261231-vi-1p5x-main-vintage/out/` (MP4 git-ignore; áp phích tracked) |
| Phụ đề | `run/261231-vi-1p5x-main-vintage/01_script/<subtitle_name>` |
| Nguồn số liệu | [`sources.md`](run/261231-vi-1p5x-main-vintage/sources.md) |
| Quy tắc đứng yên | [`_shared/video-rules.md`](_shared/video-rules.md) |
| Công cụ, engine, gotchas | [`_shared/tooling.md`](_shared/tooling.md) |
| Cấu hình máy (khóa TTS, đường dẫn ffmpeg tuỳ chọn) | `setup/.env`, `setup/.env.local` (git-ignore), [`setup/questionnaire.md`](setup/questionnaire.md) |

## Workspace kiểu ICM

Thư mục là kiến trúc agent: **entry file** [`AGENTS.md`](AGENTS.md) (định tuyến, không chứa nội dung) →
**pipeline** [`CONTEXT.md`](CONTEXT.md) → **contract từng bước** trong `stages/NN_*/CONTEXT.md` → **run**
[`run/CONTEXT.md`](run/CONTEXT.md). Factory (`_shared/`, `setup/`, `tools/`, `.agents/skills/`, `stages/`) tách
hẳn khỏi product (từng `run/<id>/`).

```
stages/                 contract + tham chiếu bản dựng (factory, không có output)
  01_script/            script.json → timeline, voice, events, SRT
  02_audio/             music, foley, mix, base_main, audio_vintage_mix
  03_render/            references/{main,vintage-collage}/ → QA stills, preview 480p, raw masters
  04_deliver/           tăng tốc theo run.speed, mux, poster, kiểm tra cuối
run/
  CONTEXT.md            contract của kệ run
  261231-vi-1p5x-main-vintage/
    run.json            tham số của run (một nhà duy nhất cho các con số này)
    script.json         nội dung lời bình theo beat
    sources.md          sổ nguồn số liệu của run
    01_script/ 02_audio/ 03_render/ 04_deliver/   output + check.md từng bước
    out/                video (git-ignore) + poster
_shared/                video-rules.md · tooling.md
_tools/                 runlib.py · tts.py · tts_quota.py · make_events.py · sync_timeline.py
                        music.py · foley_vintage.py · snap.mjs · snap-vintage.mjs · links.py · index.py
_templates/run/         khung run.json + script.json để tạo run mới
setup/                  CONTEXT.md · questionnaire.md · .env · .env.local (git-ignore)
tools/, .agents/skills/ engine & skill vendor/project-only (xem _shared/tooling.md)
```

## Pipeline

| Bước | Việc | Contract | Check |
| :--- | :--- | :--- | :--- |
| 01 | sửa `run/<id>/script.json` + `run.json`, TTS → timeline/voice/events/SRT | [`stages/01_script/CONTEXT.md`](stages/01_script/CONTEXT.md) | SRT + nguồn + key hợp lệ |
| 02 | nhạc nền, foley, mix main + mix vintage | [`stages/02_audio/CONTEXT.md`](stages/02_audio/CONTEXT.md) | nghe thử + loudness −14 LUFS / TP ≤ −1 dBTP |
| 03 | QA stills → **preview 480p** → render full | [`stages/03_render/CONTEXT.md`](stages/03_render/CONTEXT.md) | xem preview trước khi render full |
| 04 | tăng tốc theo `run.json` `speed`, mux, poster, kiểm tra cuối | [`stages/04_deliver/CONTEXT.md`](stages/04_deliver/CONTEXT.md) | probe + loudness + xem đầu/cuối |

Chạy mọi lệnh từ gốc repo và truyền `--run <id>` (đọc [`run/CONTEXT.md`](run/CONTEXT.md) để tạo run mới).
**Quy tắc preview-first (bắt buộc)** và các luật đứng yên (hình ảnh vẽ 100% bằng code, mỗi slide số liệu phải
hiện nguồn, câu chữ credit, nhạc nền nghe rõ): [`_shared/video-rules.md`](_shared/video-rules.md).

## ffmpeg trên máy mới

Repo không hard-code đường dẫn máy. Cài ffmpeg và thêm vào `PATH`, hoặc tạo `setup/.env.local` (git-ignore) với
`FFMPEG_BIN=/đường/dẫn/ffmpeg` (và `FFPROBE_BIN=...` nếu cần) — chi tiết trong
[`_shared/tooling.md`](_shared/tooling.md). Các script tự tìm bằng `_tools/runlib.py`.
