# AGENTS.md — Hướng dẫn cho AI Agent làm việc với repository này

> **Mục đích:** giúp agent mới hiểu repo trong 2 phút, biết **tạo version mới**, **sửa version cũ**, và **không làm hỏng các bản đã nghiệm thu**.
> Đọc file này **trước khi** sửa `src/`, `scripts/`, `package.json`, `docs/` hoặc `public/`.
> Ngôn ngữ làm việc: tiếng Việt (nội dung video, báo cáo). Có thể dùng tiếng Anh trong mã/comments.

---

## 1. Repo này là gì?

Dự án **Remotion + React + TypeScript** sản xuất video thuyết minh giới thiệu *Hệ thống Quản lý Vật liệu nổ công nghiệp (VLNCN)* cho **Công an Thành phố Quảng Ninh / PC06**.

- Đầu vào nghiệp vụ: [docs/QLVLNCN_08102026.pdf](docs/QLVLNCN_08102026.pdf) (bản trích text: [docs/pdf_content.json](docs/pdf_content.json)).
- Yêu cầu gốc: [docs/prompt-1.md](docs/prompt-1.md).
- Mỗi **version** là một composition độc lập, render ra một MP4 riêng trong `out/`.
- Chuẩn video: **1920×1080, 30 fps, H.264 + AAC 48 kHz stereo**. Đa số bản 147s = **4.410 frames**.

### Cấu trúc chính

| Đường dẫn | Vai trò |
|---|---|
| `src/index.tsx` | **Điểm đăng ký duy nhất** mọi `<Composition>`. Có sửa version nào cũng phải giữ nguyên các composition cũ. |
| `src/VideoPromo.tsx`, `src/scenes/`, `src/components/`, `src/styles/` | Version 1 (120s, 5 cảnh). |
| `src/v2/`, `src/v2_2/`, `src/v2_2_2/`, `src/v2_3/` | Mỗi thư mục = **một version tự chứa** (`VideoPromoVX.tsx`, `scenes/`, `components/`, `styles/themeVX.ts`). |
| `public/` | **Asset runtime** mà Remotion đọc qua `staticFile()` — ảnh, logo, `audio*/`, `recordings/`, `screenshots*/`. |
| `assets/` | Bản gốc/kho asset song song (audio, b-roll). Script thường ghi cả `assets/` lẫn `public/`. |
| `scripts/generate_audio*.py`, `generate_bgm*.py` | Tổng hợp lời bình Google TTS và nhạc nền. |
| `scripts/capture_*.py`, `record_*.py`, `test_*.py`, `inspect_*.py` | Playwright/quay màn hình web thật `dev-qn-mm.evotek.vn`. |
| `out/` | MP4 + PNG still đã render. |
| `docs/kich_ban_*.md` | Kịch bản chi tiết theo version. |
| `docs/bao_cao_nghiem_thu_*.md` | Báo cáo nghiệm thu theo version — **mẫu cần copy khi làm version mới**. |
| `.agents/skills/` | Thư viện skill tạo video/motion (đóng gói sẵn, **không phải tài liệu onboarding của repo**). |
| `.agents/scripts/` | `contact-sheet.sh`, `probe-mp4.sh`, `seek-shot.sh` — helper verify. |

### Quy tắc vàng

1. **Không ghi đè version đã phát hành.** Người dùng nhiều lần yêu cầu *"giữ nguyên 100% các bản trước"*. Mọi thay đổi tạo **version mới** (xem §3) trừ khi họ nói rõ *"sửa đúng bản X"*.
2. **Một version = một thư mục `src/<version>` + một `<Composition>` + một cặp lệnh build/still + một bộ audio riêng + một báo cáo nghiệm thu.**
3. `public/` là thư mục Remotion phục vụ; `staticFile('...')` **không** có prefix `public/`. Sai path → render lỗi/đen.
4. `credentials.json` và `.env` **bị gitignore**, chứa `google_tts_api_key`, `tts_model`, `tts_voice`, tài khoản demo (`admin`, `police`, `Business`, `url`). **Không in/log nội dung key, không commit, không đưa vào báo cáo.**
5. `.gitignore` bỏ qua `*.mp4` / `*.mp3` (ngoại lệ `public/recordings/*.mp4` đã được track), `node_modules/`, `credentials.json`, `.env`. PNG still **không** bị ignore → nhớ `git add` nếu muốn lưu. MP4/MP3 sinh ra thường chỉ tồn tại local; đừng giả định chúng có trong git.

---

## 2. Bảng các version (cập nhật tới 2026-11-16)

| Version | Composition ID | Thư mục nguồn | Audio (`public/`) | Frames | Thời lượng | Đặc điểm |
|---|---|---|---|---:|---:|---|
| 1 | `VideoPromo` | `src/`, `src/scenes/` | `audio/` | 3.600 | 120s | 5 cảnh, light theme, giọng nam `Algenib`. |
| 2 | `VideoPromoV2` | `src/v2/` | `audio_v2/` | 4.260 | 142s | 6 cảnh, Inter/Lucide, đồng bộ lời bình. |
| 2.2 | `VideoPromoV22` | `src/v2_2/` | `audio_v2_2/` | 4.410 | 147s | Logo BCA, crimson/navy, video web thật, khẩu hiệu quản trị. 5 track copy từ V2 + Scene 6 TTS mới. |
| **2.2.2** | `VideoPromoV222` | `src/v2_2_2/` | `audio_v2_2_2/` | 4.410 | 147s | Bản sửa 2.2: câu từ **"Thành phố Quảng Ninh"**, toàn bộ 6 track dùng giọng nữ miền Bắc **`vi-VN-Chirp3-HD-Callirrhoe`**. |
| 2.3 | `VideoPromoV23` | `src/v2_3/` | `audio_v2_2/` *(dùng chung)* | 4.410 | 147s | Art direction tối VibeCurb/Awwwards; **vẫn mượn audio 2.2** (giọng nam, câu "tỉnh"). |

> ⚠️ **Bẫy thường gặp:** 2.3 chia sẻ `audio_v2_2/`. Nếu regenerate `audio_v2_2/` thì **2.3 cũng đổi theo**. Muốn đổi audio riêng cho 2.3 phải tách bộ `audio_v2_3/` và cập nhật `src/v2_3/VideoPromoV2_3.tsx`.
> ⚠️ Version 1, 2, 2.2, 2.3 còn dùng câu **"tỉnh Quảng Ninh"**; chỉ 2.2.2 dùng **"Thành phố Quảng Ninh"**. Đây là **khác biệt có chủ đích theo yêu cầu khách hàng**, đừng "dọn dẹp" hàng loạt.

### Cấu trúc 6 cảnh chuẩn (147s)

| # | Nội dung | Frames | Bắt đầu |
|---|---|---:|---:|
| 1 | Bối cảnh & 58 kho chứa | 720 | 0 |
| 2 | 6 điểm nghẽn PC06 | 840 | 720 |
| 3 | Cơ sở pháp lý & kiến trúc 3 cổng / 8 bước | 720 | 1.560 |
| 4 | Cổng Doanh nghiệp (video web thật) | 720 | 2.280 |
| 5 | Cổng Công an PC06 (video web thật) | 750 | 3.000 |
| 6 | Hiệu quả quản trị & outro | 660 | 3.750 |

Mỗi cảnh trong `VideoPromoVX.tsx` có dạng: `<Series.Sequence>` chứa component cảnh + `<Series>` lồng nhau với **15 frame im lặng đầu** rồi `<Audio>` lời bình. Giữ nguyên pattern này để lời không bị cắt.

---

## 3. Cách TẠO VERSION MỚI (checklist đầy đủ)

Giả sử tạo `2.2.3` từ `2.2.2`. Thay `V2_2_2` → `V2_2_3`, `v2_2_2` → `v2_2_3`, `audio_v2_2_2` → `audio_v2_2_3`.

1. **Hỏi/chốt phạm vi** nếu yêu cầu mơ hồ ("sửa chút", "làm đẹp hơn"): thay đổi có chạm video/audio/timeline không? Có phải version mới không? Nếu người dùng chỉ muốn chỉnh bản cũ, chuyển sang §4.
2. **Copy cây nguồn**, không sửa tại chỗ:
   ```bash
   cp -r src/v2_2_2 src/v2_2_3
   ```
   Đổi tên file chứa `V2_2_2` → `V2_2_3` (`VideoPromoV2_2_2.tsx`, `HeaderNavV2_2_2.tsx`, `SubtitleBarV2_2_2.tsx`, `themeV2_2_2.ts`, `Scene*V2_2_2.tsx`). Sau đó thay **toàn bộ** identifier `V2_2_2` → `V2_2_3` và path `v2_2_2` → `v2_2_3` trong imports/exports/`THEME_*`/comment. Dùng script Python `pathlib` cho chắc, rồi `grep -rn "V2_2_2\|v2_2_2" src/v2_2_3` phải ra rỗng.
3. **Áp dụng nội dung yêu cầu** vào bản copy: văn bản hiển thị (`SubtitleBar*`, tiêu đề, header, card, outro), kịch bản TTS, màu/asset nếu có. Đồng bộ **cả phần nhìn thấy lẫn lời đọc** — hai bên dễ lệch nhau.
4. **Audio**: tạo `scripts/generate_audio_v2_2_3.py` (copy script version gốc, đổi `VOICE_NAME`, `AUDIO_DIR`, `PUBLIC_DIR`, id scene và text). Chạy:
   ```bash
   python -I scripts/generate_audio_v2_2_3.py
   ```
   Script phải ghi **cả** `assets/audio_v2_2_3/` và `public/audio_v2_2_3/`; copy BGM 147s vào bộ mới. `python -I` tránh load module lạ từ thư mục hiện tại.
5. **Cập nhật `src/index.tsx`**: thêm `import`, thêm `<Composition id="VideoPromoV223" component={VideoPromoV2_2_3} durationInFrames={4410} fps={30} width={1920} height={1080} />` kèm comment mô tả. **Chỉ thêm, không xóa/sửa** các composition cũ. ID đặt không dấu chấm theo quy ước `V22`, `V222`, `V23`.
6. **Cập nhật `package.json`**: thêm `"build:v2_2_3"` và `"still:v2_2_3"` trỏ đúng composition ID và `out/video_promo_v2_2_3.mp4`.
7. **Verify trước khi render MP4** (render 4410 frame tốn ~10 phút):
   ```bash
   npx tsc --noEmit
   npx remotion compositions src/index.tsx          # phải thấy composition mới, đúng 4410 frames
   npx remotion still src/index.tsx VideoPromoV223 out/still_v2_2_3_scene1.png --frame=120
   # ... lặp cho 6 cảnh (frame gợi ý: 120, 900, 1700, 2400, 3200, 4100)
   ```
   Đọc từng PNG bằng tool xem ảnh: đúng câu từ, không tràn/chồng/chữ bị cắt, logo/asset load được. Nếu dịch vụ `documents:visual-judge` / `pdf:visual-judge` sẵn sàng thì dùng **một** cổng judge duy nhất; nếu không khả dụng thì tự inspect và **ghi rõ trong báo cáo**.
8. **Kiểm tra audio fit**: với mỗi track, `scene_start + 0.5s + duration < scene_end`. Lấy duration bằng `ffprobe -v error -show_entries format=duration ...`. Nếu vượt → chỉnh `speakingRate` hoặc rút text, **không** kéo dài cảnh (kéo dài phải đổi tổng frames + BGM + báo cáo).
9. **Render**:
   ```bash
   npm run build:v2_2_3
   ```
   Nếu lệnh vượt timeout của tool, cho chạy nền và đọc log; đợi `Encoded 4410/4410` rồi mới báo hoàn tất.
10. **Probe file thật** (đừng tin log render):
    ```bash
    bash .agents/scripts/probe-mp4.sh out/video_promo_v2_2_3.mp4 1920x1080 30
    ffprobe -v error -show_entries format=duration,size:stream=codec_type,codec_name,sample_rate,channels -of json out/video_promo_v2_2_3.mp4
    ```
    Kiểm tra thêm mẫu âm lượng vài thời điểm (`ffmpeg -ss N -t 0.5 -af volumedetect`) để chắc có lời bình + BGM, không clipping.
11. **Báo cáo nghiệm thu**: copy `docs/bao_cao_nghiem_thu_video_v2_2_2.md` → `docs/bao_cao_nghiem_thu_video_v2_2_3.md`, cập nhật bảng yêu cầu/đáp ứng, thông số, bảng thời lượng TTS, kết quả QC, danh sách file bàn giao. Ghi rõ các bản cũ không bị ghi đè.
12. **Cập nhật lại file `AGENTS.md` này** (bảng version + timeline) để agent sau không bị thông tin cũ.

### Quy ước đặt tên

| Thành phần | Pattern | Ví dụ |
|---|---|---|
| Thư mục nguồn | `src/v` + số phiên bản, thay dấu chấm bằng gạch dưới | `src/v2_2_2/` |
| Component gốc | `VideoPromoV<x>` | `VideoPromoV2_2_2` |
| Composition ID | `VideoPromoV<x>` **bỏ dấu `_`/`.`** | `VideoPromoV222` |
| Theme | `THEME_V<x>` / `themeV<x>.ts` | `THEME_V2_2_2` |
| Scene | `Scene<n><Tên>V<x>.tsx` | `Scene6OutroV2_2_2.tsx` |
| Audio runtime | `public/audio_v<x>/scene_<n>_v<x>.mp3` + `bgm_v<x>.mp3` | `public/audio_v2_2_2/scene_1_v2_2_2.mp3` |
| Script TTS | `scripts/generate_audio_v<x>.py` | `generate_audio_v2_2_2.py` |
| Script BGM | `scripts/generate_bgm_v<x>.py` | `generate_bgm_v2_2.py` |
| Output | `out/video_promo_v<x>.mp4` | `out/video_promo_v2_2_2.mp4` |
| Still | `out/still_v<x>_scene<n>.png` | `out/still_v2_2_2_scene3.png` |
| npm script | `build:v<x>` / `still:v<x>` | `build:v2_2_2` |
| Docs | `docs/kich_ban_chi_tiet_video_v<x>.md`, `docs/bao_cao_nghiem_thu_video_v<x>.md` | `docs/bao_cao_nghiem_thu_video_v2_2_2.md` |

---

## 4. Cách SỬA MỘT VERSION ĐÃ CÓ

**Nguyên tắc:** chỉ sửa trực tiếp khi người dùng nói rõ *"sửa bản 2.2"* / *"cập nhật đúng file video_promo_v2_2.mp4"*. Khi nghi ngờ → hỏi hoặc tạo version mới (mặc định an toàn).

1. Xác định version qua **Composition ID** trong `src/index.tsx`, rồi mở đúng `src/v<x>/`. Không sửa nhầm `src/v2_3/` khi khách nói 2.2.
2. Kiểm tra **ai còn dùng chung asset**: `grep -rn "audio_v2_2\|recordings/" src/`. Đổi `public/audio_v2_2/` ảnh hưởng cả 2.2 **và** 2.3. Muốn tách → copy sang bộ mới rồi trỏ lại từng composition.
3. Văn bản thuyết minh nằm ở **3 nơi**, phải đổi đồng bộ:
   - `SubtitleBar* text=...` trong `src/v<x>/scenes/` (phụ đề nhìn thấy),
   - văn bản trong card/title/header/outro của chính scene đó,
   - `SCENES_*` / `SCENE_*_TEXT` trong `scripts/generate_audio_v<x>.py` rồi **chạy lại TTS**. Đổi chữ mà không thu âm lại → phụ đề lệch lời đọc.
4. Nếu đổi giọng: sửa `VOICE_NAME` trong script version đó (không sửa `credentials.json` chung, vì các script V1/V2/V2.2 đọc `tts_voice` từ đó). Ví dụ bản 2.2.2 khóa cứng `vi-VN-Chirp3-HD-Callirrhoe` ngay trong script.
5. Re-render **đúng một** composition bằng `npm run build:v<x>` (hoặc `npx remotion render src/index.tsx <ID> out/video_promo_v<x>.mp4`). Chấp nhận việc ghi đè MP4 của chính bản đó; **tuyệt đối không** render nhầm ID sang file bản khác.
6. Làm lại still + probe + cập nhật báo cáo nghiệm thu tương ứng. Nếu thay đổi làm khác đi nội dung đã nghiệm thu, ghi rõ trong báo cáo thay vì âm thầm sửa.

---

## 5. Audio / Google TTS

- API: `https://texttospeech.googleapis.com/v1/text:synthesize?key=...`, `languageCode: "vi-VN"`, `audioEncoding: "MP3"`, `speakingRate: 1.0`, `pitch: 0.0`. Kết quả `audioContent` base64 → ghi ra cả `assets/` và `public/`.
- Các script V1/V2/V2.2 lấy `creds.get('tts_voice', 'vi-VN-Chirp3-HD-Algenib')` → **giọng nam**. V2.2 chỉ tổng hợp lại Scene 6, 5 cảnh đầu copy từ `audio_v2/`.
- V2.2.2 dùng `vi-VN-Chirp3-HD-Callirrhoe` (**FEMALE**, Chirp 3 HD, miền Bắc) cho **cả 6 cảnh**. Khi cần giọng khác, liệt kê voices:
  ```bash
  python -I -c "import json,urllib.request; c=json.load(open('credentials.json',encoding='utf-8')); d=json.load(urllib.request.urlopen('https://texttospeech.googleapis.com/v1/voices?key='+c['google_tts_api_key'])); print('\n'.join(v['name']+' '+v['ssmlGender'] for v in d['voices'] if any(x.startswith('vi') for x in v['languageCodes'])))"
  ```
- Nhạc nền: `scripts/generate_bgm_v2_2.py` tạo ambient 147s (numpy → PCM → ffmpeg MP3) rồi copy sang `public/`. Nếu đổi tổng thời lượng video phải tạo lại BGM tương ứng.
- Voiceover được phát `volume={1.0}`, BGM `volume={0.16}`. Delay 15 frame (0.5s) đầu mỗi cảnh. Kiểm tra biên: track dài nhất từng thấy ~24s cho cảnh 28s.

---

## 6. Asset & web thật

- `public/logo-bo-cong-an.jpg`, `public/broll/`, `public/screenshots*/`, `public/recordings/` là asset dùng qua `staticFile(...)`.
- `recordings/video_enterprise_ui.mp4` (~26.4s) và `video_police_ui.mp4` (~24.1s) là **video quay thao tác web thật**, đã track trong git dù `*.mp4` bị ignore. Scene 4/5 nhúng bằng `<Video playbackRate=...>`; không xóa, không ghi đè nếu không được yêu cầu.
- Script `capture_*.py` / `record_*.py` dùng tài khoản trong `credentials.json` (`demo_app.url`, `admin`, `police`, `Business`). Chạy lại cần Playwright + mạng tới `dev-qn-mm.evotek.vn`; **không** log mật khẩu.
- Giao diện web thật đã hiển thị **"Công an thành phố Quảng Ninh"**. Các overlay Remotion bản cũ thì ghi "tỉnh" — khi chuẩn hóa câu từ nhớ cả 2 lớp.

---

## 7. Lệnh hay dùng

```bash
npm install                         # lần đầu (node_modules đã có sẵn trong workspace)
npm start                           # remotion preview src/index.tsx
npx tsc --noEmit                    # typecheck toàn bộ src/
npx remotion compositions src/index.tsx
npm run build:v2_2_2                # render MP4 147s (~10 phút, dễ quá timeout → chạy nền)
npm run still:v2_2_2                # 1 ảnh tĩnh mặc định
npx remotion still src/index.tsx VideoPromoV222 out/still_v2_2_2_scene3.png --frame=1700
bash .agents/scripts/probe-mp4.sh out/video_promo_v2_2_2.mp4 1920x1080 30
python -I scripts/generate_audio_v2_2_2.py
```

Toolchain: Node/npm, Remotion 4, React 18, TypeScript 5, Python 3 (`-I`, có numpy/PIL), `ffmpeg`/`ffprobe`. Môi trường Windows + Git Bash; dùng path tuyệt đối hoặc path tương đối workspace.

---

## 8. Bài học từ các lần sửa trước (đừng lặp lại)

- **Không** chỉnh thẳng `src/v2_2/` khi khách yêu cầu "làm version 2.2.2" — bản 2.2 phải còn nguyên để đối chiếu.
- **Không** chỉ thu âm lại Scene 6 như `generate_audio_v2_2.py` đã làm; nếu yêu cầu đổi giọng toàn video phải regenerate **6/6** track.
- **Không** quên thay `staticFile('audio_v2_2/...')` trong bản copy → bản mới vẫn phát giọng cũ.
- **Không** quên đổi `CÔNG AN TỈNH...` trong `HeaderNav*` (hiện diện trên mọi cảnh) và `SimulatedWebBrowser.tsx`.
- Render still chỉ 1 khung hình chưa đủ: dòng chữ lỗi thường nằm ở outro (frame ~4100) hoặc subtitle từng cảnh.
- Dịch vụ visual-judge có thể trả `account-connection-unavailable`; khi đó tự đọc PNG và **nói rõ** trong báo cáo thay vì giả định đã qua judge.
- MP4/MP3 bị gitignore: đừng báo "đã commit" khi chỉ render ra file local. PNG still muốn lưu thì phải `git add`.

---

## 9. Khi kết thúc một yêu cầu

Báo cáo ngắn cho người dùng gồm: link MP4, link báo cáo nghiệm thu, 2–3 dòng thay đổi chính, kết quả `tsc`/compositions/probe, và xác nhận **các bản cũ không bị ghi đè**. Nếu có bước QC bị thay thế/bỏ qua (visual-judge, không nghe được audio...), nói thẳng.
