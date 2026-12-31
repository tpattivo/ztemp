# Bạn Có Biết? 2026 — Evotek New Year Party

Video đồ họa chuyển động tiếng Việt cho tiệc cuối năm Evotek: **"Bạn Có Biết? 2026"** — phiên bản cập nhật
cho năm 2026 của dòng video *Did You Know? (Shift Happens)* (bản gốc 2018: <https://www.youtube.com/watch?v=TwtS6Jy3ll8>).

- **Thành phẩm:** `out/ban-co-biet-2026-vi.mp4` — 1920×1080, 30 fps, H.264 + AAC, **~3:06** (tốc độ 1,5×)
- **Phụ đề:** `out/did-you-know-2026.vi.srt` (đã nhân 1/1,5 theo thời gian video cuối)
- **Áp phích:** `out/poster.jpg`
- **Nguồn số liệu:** [`SOURCES.md`](SOURCES.md)
- **Quy tắc & sở thích của dự án:** [`AGENTS.md`](AGENTS.md)

## Nội dung & phong cách

- Lời bình tiếng Việt, giọng **miền Bắc** — Google Cloud TTS `vi-VN-Chirp3-HD-Callirrhoe`
  (dự phòng `vi-VN-Neural2-A`, rồi edge-tts `vi-VN-HoaiMyNeural`).
- Hình ảnh vẽ **100% bằng code** (Canvas 2D trong `film/index.html`), không video/ảnh AI, không tư liệu bản quyền.
- **Nhạc nền riêng** sinh procedural bằng numpy (`build/music.py`, 120 BPM, Am–F–C–G: pad, arp, bass, kick, hat, clap)
  trộn dưới giọng đọc với ducking −6,5 dB để luôn nghe rõ.
- **Mỗi slide có số liệu đều có thanh nguồn** ở chân trang (tên báo cáo + URL/domain), kèm số thứ tự slide `xx / 18`.
- **Không** dùng dòng credit "Lấy cảm hứng từ…"; vẫn giữ dòng
  "Làm mới cho năm 2026 bởi Evotek · Lời bình tiếng Việt, hình ảnh vẽ 100% bằng code".
- **Tốc độ 1,5×:** `film/timeline.json` dựng trên đồng hồ tốc độ tự nhiên (~279,6 s) cho renderer;
  bước cuối `setpts/1.5 + atempo=1.5` cho ra video ~186,4 s (3:06), 30 fps.

## Cấu trúc dự án

```
.
├─ AGENTS.md             # Quy tắc dự án + sở thích video (đọc trước khi sửa)
├─ SOURCES.md            # Bảng số liệu ↔ nguồn
├─ film/
│  ├─ script.json        # Kịch bản chia beat, cấu hình giọng đọc & tốc độ 1.5
│  ├─ timeline.json      # Thời điểm beat/từ (tốc độ tự nhiên) do build/tts.py sinh
│  └─ index.html         # 18 cảnh Canvas 2D + thanh nguồn từng slide
├─ build/
│  ├─ tts.py             # Google TTS theo beat → timeline + voice.wav + SRT (đã ×1/1.5)
│  ├─ tts_quota.py       # Kiểm tra API key Google TTS + ước tính quota/ký tự
│  ├─ music.py           # Nhạc nền procedural → out/music.wav
│  ├─ snap.mjs           # Chụp frame QA
│  └─ tts_usage.json     # Sổ ký tự TTS đã dùng (tự động)
├─ out/                  # Thành phẩm + audio trung gian
├─ source/               # Video gốc + phụ đề để phân tích phong cách
├─ tools/                # Engine skill được vendor để chạy offline
└─ .agents/skills/       # Agent skills cài ở phạm vi project (universal .agents, không cài global)
```

## Agent skills (project-only, universal `.agents/`)

Cài trong `.agents/skills/` — thư mục quy ước chung cho mọi coding agent (ZCode, Claude Code, Codex, Cursor…),
không cài vào thư mục global nào. Nguồn: `tools/` (vendored) từ:

| Skill | Nguồn |
| :--- | :--- |
| `rea-video` | <https://github.com/JuneYaooo/rea-video> |
| `explainer-video` | <https://github.com/doorlessai/explainer-video> |
| `animated-infographic`, `animation-principles`, `chart-animation`, `javascript-animation`, `motion-art-direction`, `remotion-video` | <https://github.com/iart-ai/motion-skills> |

Engine render nằm tại `tools/explainer-video` (đã `npm install`: `three`, `playwright-core`).

## Cấu hình

`.env` (đã git-ignore):
```
GOOGLE_TTS_API_KEY=...   # Google Cloud Text-to-Speech key
```
Kiểm tra key + quota: `python build/tts_quota.py` — xác nhận key hợp lệ, đếm 40 giọng vi-VN, chạy 1 probe
tổng hợp 10 ký tự, đối chiếu 3.994 ký tự/lần chạy với free tier 1.000.000 ký tự/tháng của Chirp3-HD/Neural2.
Google không cho đọc số quota còn lại chỉ với API key (quota theo project, cần OAuth/Cloud Console),
nên script chỉ theo dõi sổ ký tự nội bộ `build/tts_usage.json`.

## Chạy lại toàn bộ

```bash
# 1. Kịch bản: sửa film/script.json (text, voice, speed). Hình ảnh: film/index.html
python build/tts.py                          # Google TTS từng beat + timeline.json + voice.wav + SRT
python build/music.py                        # nhạc nền 120 BPM → out/music.wav
python - <<'PY'                              # cập nhật out/events.json (whoosh/stamp/pop/chime) từ timeline
import json; tl=json.load(open('film/timeline.json',encoding='utf-8'))
ev=[{'t':round(b['start']+0.02,2),'sfx':'whoosh','gain':0.42} for b in tl['beats'] if b['id']!='B0']
json.dump(ev, open('out/events.json','w',encoding='utf-8'), indent=1)
PY
D=$(python -c "import json;print(json.load(open('film/timeline.json'))['duration'])")
python tools/explainer-video/core/audio/mix_master.py --duration $D --bgm none \
  --bgm-file out/music.wav --bgm-gain 0.62 --duck-db -6.5 --voice out/voice.wav --voice-offset 0 \
  --events-json out/events.json --out out/mix.wav

# 2. Render 20 fps (master tốc độ tự nhiên), rồi tăng tốc 1,5× → đúng 30 fps
node tools/explainer-video/core/render/render-video.mjs film/index.html --aspect 16:9 --fps 20 \
  --duration $D --audio out/mix.wav --out out/ban-co-biet-2026-vi.raw.mp4
ffmpeg -y -i out/ban-co-biet-2026-vi.raw.mp4 -vf "setpts=PTS/1.5" -af "atempo=1.5" -r 30 \
  -c:v libx264 -preset medium -crf 19 -pix_fmt yuv420p -c:a aac -b:a 192k -movflags +faststart \
  out/ban-co-biet-2026-vi.mp4

# QA nhanh
node build/snap.mjs --frac 0.72             # 1 frame mỗi beat → out/qa/
```

> Lưu ý: `tools/explainer-video/core/audio/mix_master.py` đã được vá cục bộ
> (`uniform_filter1d` thay `np.convolve`, thêm `--bgm-file` và `--duck-db`).
> Xoá cache một beat: xoá `build/voice/<ID>.*` rồi chạy lại `build/tts.py`.

## Ghi chú sản xuất

- **Beat & thời lượng:** 16 beat nội dung + title + credits. Tốc độ tự nhiên 279,61 s → sau 1,5× còn 186,41 s (3:06).
- **Âm thanh:** voice + nhạc nền + 25 sự kiện SFX; master đạt −14 LUFS / −1,5 dBTP.
- **Số liệu minh hoạ beat "Trong lúc video này đang trình chiếu":** YouTube 500 giờ/phút → ~2.500 giờ;
  Waymo 925.000 chuyến/tuần ≈ 92 chuyến/phút → ~480 chuyến; trợ lý AI "hàng triệu câu hỏi" (ước lượng).
