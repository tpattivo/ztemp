# Bạn Có Biết? 2026 — Evotek New Year Party

Video đồ họa chuyển động tiếng Việt cho tiệc cuối năm Evotek: **"Bạn Có Biết? 2026"** — phiên bản cập nhật
cho năm 2026 của dòng video *Did You Know? (Shift Happens)* (bản gốc 2018: <https://www.youtube.com/watch?v=TwtS6Jy3ll8>).

- **Thành phẩm:** `out/ban-co-biet-2026-vi.mp4` — 1920×1080, 30 fps, H.264 + AAC, **~3:06** (tốc độ 1,5×)
- **Bản Vintage Engraving Collage (style variant):** `out/ban-co-biet-2026-vi-vintage-collage.mp4` — cùng lời bình,
  cùng số liệu và nguồn, cùng 1,5×; hình ảnh vẽ bằng code theo style `vintage-collage` (xem
  [`film-vintage-collage/README.md`](film-vintage-collage/README.md), [`TREATMENT.md`](film-vintage-collage/TREATMENT.md))
- **Phụ đề:** `out/did-you-know-2026.vi.srt` (đã nhân 1/1,5 theo thời gian video cuối — dùng cho cả hai bản)
- **Áp phích:** `out/poster.jpg` (bản chính), `out/poster-vintage-collage.jpg` (bản collage)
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
- **Bản Vintage Engraving Collage:** cùng kịch bản/timeline/nhạc-giọng gốc (nhạc + giọng đọc được tái sử dụng từ
  `out/ban-co-biet-2026-vi.mp4`, bổ sung lớp foley giấy thủ công bằng numpy); hình ảnh là giấy xé, bản khắc
  copperplate và phiếu chữ máy đánh chữ — tất cả sinh 100% bằng code (`film-vintage-collage/bake.py` +
  `index.html`), không dùng ảnh scan/tư liệu/AI. Footer nguồn từng slide giữ nguyên trong `SOURCE`.

## Cấu trúc dự án

```
.
├─ AGENTS.md             # Quy tắc dự án + sở thích video (đọc trước khi sửa)
├─ SOURCES.md            # Bảng số liệu ↔ nguồn
├─ film/
│  ├─ script.json        # Kịch bản chia beat, cấu hình giọng đọc & tốc độ 1.5
│  ├─ timeline.json      # Thời điểm beat/từ (tốc độ tự nhiên) do build/tts.py sinh
│  └─ index.html         # 18 cảnh Canvas 2D + thanh nguồn từng slide
├─ film-vintage-collage/ # Bản style "Vintage Engraving Collage" (cùng timeline/nội dung)
│  ├─ TREATMENT.md       # Hướng xử lý theo style (3 cấu trúc ứng viên → chọn "ledger of the decade")
│  ├─ README.md          # Cách bake + render + trộn foley cho bản collage
│  ├─ bake.py            # Sinh sprite thủ công bằng code (giấy cũ, giấy xé, bản khắc, hatch)
│  ├─ parts/             # Sprite đã bake + manifest.json
│  ├─ fonts/             # Playfair Display + IBM Plex Mono (OFL, tiếng Việt)
│  ├─ timeline.json      # Bản sao timeline của film/ (đồng hồ tự nhiên)
│  └─ index.html         # Engine collage Canvas 2D: paper physics, slips, ransom, data engraving
├─ build/
│  ├─ tts.py             # Google TTS theo beat → timeline + voice.wav + SRT (đã ×1/1.5)
│  ├─ tts_quota.py       # Kiểm tra API key Google TTS + ước tính quota/ký tự
│  ├─ music.py           # Nhạc nền procedural → out/music.wav
│  ├─ foley_vintage.py   # Lớp foley giấy cho bản collage → out/vintage/foley.wav
│  ├─ snap.mjs           # Chụp frame QA (bản chính)
│  ├─ snap-vintage.mjs   # Chụp frame QA (bản collage)
│  └─ tts_usage.json     # Sổ ký tự TTS đã dùng (tự động)
├─ out/                  # Thành phẩm + audio trung gian (out/vintage/ là scratch, đã git-ignore)
├─ source/               # Video gốc + phụ đề để phân tích phong cách
├─ tools/                # Engine skill được vendor để chạy offline
│  └─ lemo-opuscar/      # Thư viện style của skill lemo-opuscar (bản rút gọn, offline)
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
| `lemo-opuscar` | <https://github.com/lemomo-ai/lemo-opuscar> |

Engine render nằm tại `tools/explainer-video` (đã `npm install`: `three`, `playwright-core`).
Thư viện của `lemo-opuscar` được vendor rút gọn tại `tools/lemo-opuscar` (guide, `core/`, `styles/*/STYLE.md`
và demo `vintage-collage`; bỏ `.git`, `styleboard`, demo/poster của style khác). Chạy setup với
`LEMO_OPUSCAR_HOME="$PWD/tools/lemo-opuscar"` — không clone vào `~/lemo-opuscar`.
Bản collage dùng skill như thư viện style/tham chiếu và **tái sử dụng pipeline render của `tools/explainer-video`**
(`playwright-core` + Chrome), không cần cài `.venv`/Chromium riêng của lemo-opuscar (`setup.sh deps`).

## Cấu hình

`.env` (được track trong git theo quyết định của chủ dự án):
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

# 2. PREVIEW 480p trước (bắt buộc — xem quy tắc "Preview-first rendering" trong AGENTS.md)
node tools/explainer-video/core/render/render-video.mjs film/index.html --aspect 16:9 --fps 12 --scale 0.444 \
  --duration $D --audio out/mix.wav --out out/preview/main.raw.mp4
ffmpeg -y -i out/preview/main.raw.mp4 -vf "setpts=PTS/1.5" -af "atempo=1.5" -r 18 \
  -c:v libx264 -preset veryfast -crf 27 -pix_fmt yuv420p -c:a aac -b:a 128k -movflags +faststart \
  out/preview/main.preview.mp4
#    → xem out/preview/main.preview.mp4; đạt yêu cầu mới sang bước 3

# 3. Render 1080p 20 fps (master tốc độ tự nhiên), rồi tăng tốc 1,5× → đúng 30 fps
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

## Bản Vintage Engraving Collage (style variant)

Dựng bằng skill `lemo-opuscar`, style `vintage-collage` (`tools/lemo-opuscar/styles/vintage-collage/STYLE.md`).
Giữ nguyên kịch bản, số liệu, nguồn, lời bình và nhạc nền của bản chính; hình ảnh đổi hoàn toàn sang giấy xé,
bản khắc copperplate, phiếu chữ máy đánh chữ, tem/phiếu giấy. **Không dùng scan hay ảnh AI** — mọi "bản in"
được sinh bằng code (`film-vintage-collage/bake.py`: đường khắc có độ dày theo sắc độ, mép xé fractal, vân giấy)
để giữ quy tắc "hình ảnh vẽ 100% bằng code" của dự án.

```bash
python film-vintage-collage/bake.py          # sprite → film-vintage-collage/parts/ (nếu chưa có)
python build/foley_vintage.py                # foley giấy → out/vintage/foley.wav
node build/snap-vintage.mjs --frac 0.8       # QA stills → out/qa-vintage/

# 480p preview trước (bắt buộc): 852×480, 12 fps tự nhiên → 18 fps sau 1,5×
node tools/explainer-video/core/render/render-video.mjs film-vintage-collage/index.html \
  --aspect 16:9 --fps 12 --scale 0.444 --duration 279.608 --out out/preview/vintage.raw.mp4
FF="C:/Program Files/File Converter/ffmpeg.exe"   # ffmpeg 7+ có trong PATH
"$FF" -y -i out/preview/vintage.raw.mp4 -i out/vintage/audio_mix.wav \
  -filter_complex "[0:v]setpts=PTS/1.5,fps=18[v]" -map "[v]" -map 1:a \
  -c:v libx264 -preset veryfast -crf 27 -pix_fmt yuv420p -c:a aac -b:a 128k -movflags +faststart \
  -shortest out/preview/vintage.preview.mp4
#    → xem preview; đạt yêu cầu mới render 1080p:

node tools/explainer-video/core/render/render-video.mjs film-vintage-collage/index.html \
  --aspect 16:9 --fps 20 --duration 279.608 --out out/vintage/raw.mp4

# FF="C:/Program Files/File Converter/ffmpeg.exe"   # ffmpeg 7+ có trong PATH
"$FF" -y -i out/ban-co-biet-2026-vi.mp4 -vn -ac 2 -ar 48000 out/vintage/base.wav
"$FF" -y -i out/vintage/base.wav -i out/vintage/foley.wav \
  -filter_complex "[0:a]volume=0.94[a];[1:a]volume=0.34[f];[a][f]amix=inputs=2:duration=first:normalize=0,alimiter=limit=0.87:level=false" \
  out/vintage/audio_mix.wav
"$FF" -y -i out/vintage/raw.mp4 -i out/vintage/audio_mix.wav \
  -filter_complex "[0:v]setpts=PTS/1.5,fps=30,noise=alls=3:allf=t+u[v]" -map "[v]" -map 1:a \
  -c:v libx264 -preset medium -crf 19 -pix_fmt yuv420p -c:a aac -b:a 192k -movflags +faststart \
  -shortest out/ban-co-biet-2026-vi-vintage-collage.mp4
```

- Chi tiết hướng xử lý: [`film-vintage-collage/TREATMENT.md`](film-vintage-collage/TREATMENT.md).
- Footer nguồn từng slide và dòng credit "Làm mới cho năm 2026 bởi Evotek · Lời bình tiếng Việt, hình ảnh vẽ
  100% bằng code" được giữ nguyên; không có dòng "Lấy cảm hứng từ…".
- File scratch trong `out/vintage/` (`*.wav`, `raw.mp4`) và `out/qa-vintage/` đã git-ignore; sprite trong
  `film-vintage-collage/parts/` được track để render lại không cần bake.

## Ghi chú sản xuất

- **Beat & thời lượng:** 16 beat nội dung + title + credits. Tốc độ tự nhiên 279,61 s → sau 1,5× còn 186,41 s (3:06).
- **Âm thanh:** voice + nhạc nền + 25 sự kiện SFX; master đạt −14 LUFS / −1,5 dBTP.
- **Số liệu minh hoạ beat "Trong lúc video này đang trình chiếu":** YouTube 500 giờ/phút → ~2.500 giờ;
  Waymo 925.000 chuyến/tuần ≈ 92 chuyến/phút → ~480 chuyến; trợ lý AI "hàng triệu câu hỏi" (ước lượng).
