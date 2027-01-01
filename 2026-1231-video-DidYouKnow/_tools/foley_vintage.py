"""Paper foley layer for the vintage-collage cut.

Procedural only (numpy): paper slides for the seam wipes, pats/slaps under ransom letters and
dropped plates, a flutter under the confetti, a thump under the closing seal. Timed from
the run timeline (run/<id>/01_script/timeline.json) on the natural clock, then written on the
final sped-up clock (so it lines up with base_main.wav, extracted from the main cut's final master).

Run: python _tools/foley_vintage.py [--run <id>]  -> run/<id>/02_audio/foley.wav (48 kHz stereo)
"""
import sys
import json, math, os, re, sys, wave
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import runlib

ROOT = runlib.ROOT
SR = 48000
TL = SPEED = DUR_FINAL = N = None
BUF_L = BUF_R = None


def norm(s):
    return re.sub(r"[^a-zà-ỹ0-9]", "", s.lower())


def W_(b, tok, nth=0, fb=0.5):
    k = norm(tok); ws = b["words"] or []; c = 0
    for i in range(len(ws)):
        for ln in range(1, 5):
            if i + ln <= len(ws) and norm("".join(w["text"] for w in ws[i:i + ln])) == k:
                if c == nth:
                    return ws[i]["start"]
                c += 1; break
    return b["start"] + fb * (b["end"] - b["start"])


def filt_noise(n, lo, hi, seed):
    r = np.random.default_rng(seed)
    x = r.standard_normal(n).astype(np.float32)
    X = np.fft.rfft(x)
    f = np.fft.rfftfreq(n, 1 / SR)
    w = 1 / (1 + (lo / np.maximum(f, 1)) ** 8) * 1 / (1 + (f / hi) ** 8)
    y = np.fft.irfft(X * w, n)
    return (y / (np.abs(y).max() + 1e-9)).astype(np.float32)


def synth(kind, seed=0):
    r = np.random.default_rng(seed)
    if kind == "seam":
        n = int(0.44 * SR); t = np.arange(n) / SR
        x = filt_noise(n, 200, 1500, seed)
        env = np.sin(np.pi * np.clip(t / 0.44, 0, 1)) ** 1.5
        grain = 0.75 + 0.25 * np.sin(2 * np.pi * (23 + r.uniform(-4, 4)) * t + r.uniform(0, 6))
        return 0.55 * x * env * grain
    if kind == "pat":
        n = int(0.14 * SR); t = np.arange(n) / SR
        burst = filt_noise(n, 450, 3200, seed) * np.exp(-t / 0.022)
        thud = np.sin(2 * np.pi * 82 * t) * np.exp(-t / 0.045)
        return 0.65 * burst + 0.55 * thud
    if kind == "slap":
        n = int(0.16 * SR); t = np.arange(n) / SR
        burst = filt_noise(n, 900, 5200, seed) * np.exp(-t / 0.020)
        thud = np.sin(2 * np.pi * 96 * t) * np.exp(-t / 0.05)
        return 0.75 * burst + 0.5 * thud
    if kind == "thump":
        n = int(0.30 * SR); t = np.arange(n) / SR
        thud = np.sin(2 * np.pi * 58 * t) * np.exp(-t / 0.09)
        paper = filt_noise(n, 300, 2000, seed) * np.exp(-t / 0.05)
        return 0.8 * thud + 0.35 * paper
    if kind == "flutter":
        n = int(0.70 * SR); t = np.arange(n) / SR
        x = filt_noise(n, 500, 2600, seed)
        env = np.sin(np.pi * np.clip(t / 0.70, 0, 1)) ** 1.2
        am = 0.55 + 0.45 * np.sin(2 * np.pi * (14 + r.uniform(-3, 3)) * t + r.uniform(0, 6))
        return 0.32 * x * env * am
    return np.zeros(1, np.float32)


def setup(run_id=None):
    """Load the run timeline and allocate buffers (called from main)."""
    global TL, SPEED, DUR_FINAL, N, BUF_L, BUF_R
    rid, p, run_cfg, _script = runlib.load_run(run_id)
    TL = json.load(open(os.path.join(p["01_script"], "timeline.json"), encoding="utf-8"))
    SPEED = float(TL.get("speed", run_cfg.get("speed", 1.0)))
    DUR_FINAL = TL["duration"] / SPEED
    N = int((DUR_FINAL + 0.6) * SR)
    BUF_L = np.zeros(N, np.float32)
    BUF_R = np.zeros(N, np.float32)
    return p


def add(nat_t, kind, gain=1.0, pan=0.0, seed=0):
    t = nat_t / SPEED
    i0 = int(t * SR)
    if i0 < 0 or i0 >= N:
        return
    x = synth(kind, seed) * gain
    i1 = min(N, i0 + len(x))
    seg = x[:i1 - i0]
    gl = math.cos((pan + 1) * math.pi / 4); gr = math.sin((pan + 1) * math.pi / 4)
    BUF_L[i0:i1] += seg * gl
    BUF_R[i0:i1] += seg * gr


def beat(bid):
    return next(b for b in TL["beats"] if b["id"] == bid)


def main():
    global BUF_L, BUF_R
    run_id, _rest = runlib.pop_run_arg(sys.argv[1:])
    p = setup(run_id)
    beats = TL["beats"]
    # 1) seam wipes + entry rustle for every beat after the title
    for k, b in enumerate(beats):
        if k == 0:
            continue
        add(b["start"] + 0.02, "seam", 0.90, pan=(-0.35 if k % 2 else 0.35), seed=100 + k)
        add(b["start"] + 0.06, "pat", 0.35, pan=0.0, seed=140 + k)

    # 2) ransom letters: one slap per character
    def ransom_times(text, t0, step, seed):
        for i, ch in enumerate(text):
            if ch == " ":
                continue
            r = np.random.default_rng(seed + i)
            add(t0 + i * step, "slap", 0.80 + 0.25 * r.uniform(-1, 1), pan=r.uniform(-0.4, 0.4), seed=seed + i * 7)

    ransom_times("BẠN CÓ BIẾT?", 0.55, 0.115, 200)
    b1 = beat("B1")
    ransom_times("CẤP SỐ NHÂN", W_(b1, "tăng", 0, 0.52), 0.072, 300)
    b12 = beat("B12")
    ransom_times("NGƯỜI HỌC NHANH NHẤT.", W_(b12, "Người", 0, 0.74) + 0.35, 0.075, 400)

    # 3) thumps / pats under dropped plates and key reveals
    b0 = beat("B0"); add(b0["start"] + 1.30, "thump", 1.0, 0.15, 500); add(b0["start"] + 1.95, "pat", 0.6, 0.1, 501)
    b2 = beat("B2")
    t84 = W_(b2, "Năm", 0, .02); t92 = W_(b2, "Năm", 1, .16); t08 = W_(b2, "Năm", 2, .30)
    tNow = W_(b2, "Còn", 0, .46); t73 = W_(b2, "gần", 0, .70); t22 = W_(b2, "Nhưng", 0, .86)
    for i, t in enumerate((t84, t92, t08, tNow, t73, t22)):
        add(t + 0.08, "pat", 0.55, -0.2 + 0.08 * i, 510 + i); add(t + 0.30, "thump", 0.45, 0.1, 520 + i)
    b3 = beat("B3")
    for i, tok in enumerate(("Radio", "Tivi", "Internet", "iPhone", "ChatGPT")):
        t = W_(b3, tok, 0, [.04, .22, .34, .44, .52][i])
        add(t + 0.28, "pat", 0.45, -0.25 + 0.1 * i, 540 + i)
    add(W_(b3, "Đến", 1, .70) + 0.15, "thump", 0.7, 0.1, 550)
    add(W_(b3, "AI tạo sinh", 0, .86) + 0.12, "thump", 0.7, -0.1, 551)
    b4 = beat("B4"); add(W_(b4, "Và", 0, .82), "slap", 0.9, 0.05, 560); add(W_(b4, "Và", 0, .82) + 0.28, "thump", 0.6, 0.1, 561)
    b4b = beat("B4b")
    for i, t in enumerate((b4b["start"], W_(b4b, "Cơ", 0, .34), W_(b4b, "Khoảng", 0, .68))):
        add(t + 0.08, "thump", 0.55, -0.15 + 0.15 * i, 570 + i)
    b5 = beat("B5")
    for i, t in enumerate((b5["start"], W_(b5, "Tác", 0, .30), W_(b5, "Chi", 0, .56), W_(b5, "AI", 2, .82))):
        add(t + 0.1, "pat", 0.5, 0.1 * i - 0.1, 580 + i)
    add(W_(b5, "AI", 2, .82) + 0.1, "slap", 0.7, 0.1, 585)
    b5b = beat("B5b")
    for i, t in enumerate((b5b["start"], W_(b5b, "Gần", 0, .38), W_(b5b, "Một", 0, .72))):
        add(t + 0.08, "thump", 0.55, 0.15 - 0.15 * i, 590 + i)
    b6 = beat("B6")
    for i, t in enumerate((b6["start"], W_(b6, "Một nửa", 0, .44), W_(b6, "AI đã", 0, .62), W_(b6, "nhưng vẫn", 0, .84))):
        add(t + 0.1, "pat", 0.55, 0.1 - 0.1 * i, 600 + i)
    add(W_(b6, "nhưng vẫn", 0, .84), "thump", 0.65, 0.0, 605)
    b7 = beat("B7")
    for i, t in enumerate((b7["start"], W_(b7, "phục", 0, .28), W_(b7, "triệu", 0, .52), W_(b7, "Riêng", 0, .76))):
        add(t + 0.08, "pat", 0.5, -0.1 + 0.08 * i, 610 + i)
    add(W_(b7, "Riêng", 0, .76) + 0.12, "thump", 0.6, 0.1, 615)
    b8 = beat("B8")
    for i, t in enumerate((b8["start"], W_(b8, "Unitree", 0, .38), W_(b8, "Ở", 0, .62), W_(b8, "Bạn", 0, .86))):
        add(t + 0.08, "pat", 0.5, 0.1 * i - 0.15, 620 + i)
    add(W_(b8, "Bạn", 0, .86) + 0.12, "thump", 0.6, 0.05, 625)
    b9 = beat("B9")
    add(b9["start"] + 0.1, "pat", 0.5, -0.2, 630); add(W_(b9, "Dự", 0, .56) + 0.1, "thump", 0.7, 0.15, 631)
    b10 = beat("B10")
    for i, t in enumerate((b10["start"], W_(b10, "Bảy mươi ba", 0, .56), W_(b10, "Nhưng", 0, .74), W_(b10, "Khoảng", 0, .86))):
        add(t + 0.08, "pat", 0.5, 0.1 * i - 0.1, 640 + i)
    add(W_(b10, "Khoảng", 0, .86) + 0.05, "thump", 0.55, 0.15, 645)
    b11 = beat("B11")
    add(b11["start"] + 0.1, "pat", 0.5, -0.15, 650); add(W_(b11, "Bạn", 0, .86) + 0.02, "slap", 0.75, 0.0, 651)
    add(W_(b11, "Bạn", 0, .86) + 0.2, "slap", 0.7, 0.1, 652)
    for i, tok in enumerate(("Tốc", "Công", "Nhưng", "Người")):
        add(W_(b12, tok, 0, [.06, .24, .46, .74][i]) + 0.05, "pat", 0.5, 0.1 * i - 0.15, 660 + i)
    b13 = beat("B13")
    add(b13["start"] + 3.0, "thump", 0.7, -0.1, 670); add(W_(b13, "Vậy", 0, .34) + 0.05, "thump", 0.55, 0.1, 671)
    add(W_(b13, "Vậy", 0, .34) + 0.5, "seam", 0.55, 0.0, 672)
    add(W_(b13, "Mà", 0, .62), "thump", 0.65, 0.0, 673); add(W_(b13, "cùng nhau", 0, .76), "slap", 0.65, 0.15, 674)
    add(W_(b13, "trong", 0, .86), "pat", 0.5, 0.0, 675)
    b14 = beat("B14")
    add(b14["start"] + 0.12, "thump", 0.6, -0.1, 680); add(b14["start"] + 0.52, "slap", 0.8, 0.05, 681)
    add(b14["start"] + 0.86, "thump", 0.85, 0.1, 682)
    add(b14["start"] + 0.18, "flutter", 0.9, 0.0, 683); add(b14["start"] + 0.55, "flutter", 0.75, 0.2, 684)
    b15 = beat("B15")
    for i in range(6):
        add(b15["start"] + 0.45 + i * 0.16, "pat", 0.35, -0.1 + 0.04 * i, 690 + i)
    add(b15["start"] + 1.4, "pat", 0.4, 0.0, 697); add(b15["start"] + 1.75, "pat", 0.35, 0.0, 698)
    add(b15["start"] + 2.9, "thump", 1.0, 0.25, 699); add(b15["start"] + 2.9, "slap", 0.7, 0.25, 700)

    # soft limiter / peak normalise
    peak = max(np.abs(BUF_L).max(), np.abs(BUF_R).max())
    if peak > 1e-6:
        k = 0.86 / peak
        BUF_L *= k; BUF_R *= k
    out = np.stack([BUF_L, BUF_R], axis=1)
    pcm = np.clip(out * 32767, -32768, 32767).astype(np.int16)
    path = os.path.join(p["02_audio"], "foley.wav")
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with wave.open(path, "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())
    print("foley ->", path, "peak", round(float(peak), 2), "len", round(N / SR, 2), "s")


if __name__ == "__main__":
    main()
