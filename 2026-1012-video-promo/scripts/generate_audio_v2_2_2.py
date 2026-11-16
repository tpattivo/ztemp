import os
import json
import urllib.request
import base64
import shutil
import subprocess

# Version 2.2.2: Female Northern Vietnamese voice (Google Chirp 3 HD).
VOICE_NAME = 'vi-VN-Chirp3-HD-Callirrhoe'
AUDIO_DIR = 'assets/audio_v2_2_2'
PUBLIC_DIR = 'public/audio_v2_2_2'

os.makedirs(AUDIO_DIR, exist_ok=True)
os.makedirs(PUBLIC_DIR, exist_ok=True)

# Ambient score is unchanged; keep it versioned with the new audio set.
shutil.copy('assets/audio_v2_2/bgm_v2_2.mp3', f'{AUDIO_DIR}/bgm_v2_2_2.mp3')
shutil.copy('assets/audio_v2_2/bgm_v2_2.mp3', f'{PUBLIC_DIR}/bgm_v2_2_2.mp3')

with open('credentials.json', 'r', encoding='utf-8') as f:
    creds = json.load(f)

API_KEY = creds['google_tts_api_key']

SCENES_V2_2_2 = [
    {
        "id": "scene_1_v2_2_2",
        # Scene 1 subtitle: "Thành phố Quảng Ninh là trung tâm công nghiệp khai khoáng..."
        "text": "Thành phố Quảng Ninh là trung tâm công nghiệp khai khoáng lớn nhất cả nước, với đặc thù khai thác than hầm lò, lộ thiên và thi công xây dựng quy mô lớn. Trên toàn địa bàn hiện có 58 kho chứa vật liệu nổ công nghiệp đang hoạt động ngày đêm, cùng hàng chục doanh nghiệp cung ứng, vận chuyển và sử dụng. Khối lượng thuốc nổ, kíp nổ lưu chuyển liên tục đặt ra yêu cầu tuyệt đối về an ninh, an toàn trật tự xã hội."
    },
    {
        "id": "scene_2_v2_2_2",
        "text": "Qua khảo sát thực tế tại Phòng PC06 và các đơn vị trọng điểm như Hóa chất mỏ, Than Núi Béo, Than Uông Bí, công tác quản lý thủ công trước đây bộc lộ nhiều điểm nghẽn: Đối soát mua bán chậm trễ; Kiểm tra xác nhận kho mất từ nửa ngày đến hai ngày; Dữ liệu GPS lưu riêng lẻ khó hậu kiểm; Cơ quan quản lý khó nắm tồn kho tức thời; Và đặc biệt là sự gián đoạn nghiệp vụ tại vùng cửa lò, hầm sâu không có sóng viễn thông."
    },
    {
        "id": "scene_3_v2_2_2",
        "text": "Bám sát Nghị quyết 57 của Bộ Chính trị, Đề án 06 của Chính phủ và các Thông tư chỉ đạo của Bộ Công an, Công an Thành phố Quảng Ninh tiên phong xây dựng Giải pháp Quản lý Vật liệu nổ công nghiệp tập trung. Hệ thống liên thông 3 cổng nghiệp vụ gồm: Cổng Công an PC06, Cổng Doanh nghiệp và Cổng Quản trị, cùng vận hành trên một cơ sở dữ liệu duy nhất với nhật ký truy vết bất biến."
    },
    {
        "id": "scene_4_v2_2_2",
        "text": "Tại Cổng Doanh nghiệp, mọi thao tác được số hóa toàn trình: Đơn vị lập đăng ký tiếp nhận, đề nghị xuất kho gửi trực tuyến; Phiếu xuất nhập tự động cập nhật sổ tồn theo tỷ lệ sức chứa thiết kế; Hồ sơ phương tiện, nhân sự có chứng chỉ được quản lý chặt chẽ; Đặc biệt, cơ chế in phiếu kèm mã QR thông minh cho phép ghi nhận an toàn tại cửa lò mất sóng và tự động đồng bộ ngay khi kết nối lại mạng."
    },
    {
        "id": "scene_5_v2_2_2",
        "text": "Cổng Công an PC06 giữ vai trò trung tâm giám sát thông minh: Dashboard cung cấp bức tranh tồn kho toàn thành phố thời gian thực, tự động cảnh báo sớm kho vượt hạn mức hoặc giấy phép sắp hết hạn; Tính năng Cặp liên thông tự động đối chiếu hai chiều bên bán và bên mua; Quy trình phê duyệt và cấp số điện tử tức thì thay thế ký giấy; Mã QR định danh trọn vòng đời; Và bản đồ số hậu kiểm lộ trình vận chuyển GPS minh bạch."
    },
    {
        "id": "scene_6_v2_2_2",
        "text": "Hệ thống tạo bước đột phá trong chuyển đổi số công tác quản trị: Giúp Lãnh đạo chỉ đạo điều hành trên dữ liệu số thời gian thực, tối ưu hóa quy trình nghiệp vụ, minh bạch hóa thủ tục cho doanh nghiệp. Công an Thành phố Quảng Ninh: Tiên phong chuyển đổi số công tác quản trị, kiến tạo môi trường minh bạch, hiện đại và phát triển bền vững."
    },
]


def synthesize_scene(scene):
    url = f"https://texttospeech.googleapis.com/v1/text:synthesize?key={API_KEY}"
    print(f"Synthesizing {scene['id']} with {VOICE_NAME}...")
    data = {
        "input": {"text": scene["text"]},
        "voice": {
            "languageCode": "vi-VN",
            "name": VOICE_NAME,
        },
        "audioConfig": {
            "audioEncoding": "MP3",
            "speakingRate": 1.0,
            "pitch": 0.0,
        },
    }
    req = urllib.request.Request(
        url,
        data=json.dumps(data).encode("utf-8"),
        headers={"Content-Type": "application/json"},
    )
    with urllib.request.urlopen(req) as resp:
        res = json.loads(resp.read().decode("utf-8"))
        audio_bytes = base64.b64decode(res["audioContent"])

    out_file = f"{AUDIO_DIR}/{scene['id']}.mp3"
    pub_file = f"{PUBLIC_DIR}/{scene['id']}.mp3"
    with open(out_file, "wb") as f_out:
        f_out.write(audio_bytes)
    with open(pub_file, "wb") as f_out:
        f_out.write(audio_bytes)

    duration = subprocess.check_output([
        'ffprobe', '-v', 'error', '-show_entries', 'format=duration',
        '-of', 'default=noprint_wrappers=1:nokey=1', pub_file,
    ]).decode().strip()
    print(f"  -> Saved {pub_file} ({len(audio_bytes)} bytes, {float(duration):.3f}s)")


if __name__ == '__main__':
    for scene in SCENES_V2_2_2:
        synthesize_scene(scene)
