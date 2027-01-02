#!/usr/bin/env python3
"""Synthesize the Vietnamese narration beat-by-beat, build a timed timeline, voice track and SRT.

Primary engine : Google Cloud Text-to-Speech (northern Vietnamese voice, e.g. vi-VN-Chirp3-HD-Callirrhoe)
Fallback       : edge-tts (vi-VN-HoaiMyNeural) -> gTTS
The Google API key is read from setup/.env (GOOGLE_TTS_API_KEY=...).
Paths (per run): run/<id>/script.json + run.json -> run/<id>/01_script/{timeline.json, voice.wav,
subtitle SRT, tts_usage.json}; cache run/<id>/01_script/cache/voice/.
Run id comes from --run <id>, RUN_ID, or the single run under run/.
Final playback speed is run.json `speed`: timeline.json keeps the natural-speed clock used by
the scene renderer; the SRT is written already scaled to the sped-up video.
"""
import sys
import asyncio
import base64
import hashlib
import json
import os
import re
import subprocess
import time
import urllib.error
import urllib.request
import wave

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import runlib

ROOT = runlib.ROOT
SR = 48000
GOOGLE_KEY = runlib.load_env().get("GOOGLE_TTS_API_KEY")


def synth_google(text, voice, lang, speaking_rate, mp3_path):
    """Google Cloud TTS v1. No word boundaries are returned, so word times are estimated later
    proportionally to word length (good enough for sentence-synced kinetic typography)."""
    if not GOOGLE_KEY:
        raise RuntimeError("GOOGLE_TTS_API_KEY missing in setup/.env")
    body = {
        "input": {"text": text},
        "voice": {"languageCode": lang, "name": voice},
        "audioConfig": {"audioEncoding": "MP3", "speakingRate": float(speaking_rate), "pitch": 0.0, "volumeGainDb": 0.0},
    }
    req = urllib.request.Request(
        "https://texttospeech.googleapis.com/v1/text:synthesize?key=" + GOOGLE_KEY,
        data=json.dumps(body).encode("utf-8"),
        headers={"Content-Type": "application/json"},
    )
    last = None
    for attempt in range(5):
        try:
            with urllib.request.urlopen(req, timeout=90) as r:
                d = json.load(r)
            audio = base64.b64decode(d["audioContent"])
            if len(audio) < 1000:
                raise RuntimeError("empty audio")
            open(mp3_path, "wb").write(audio)
            return []
        except urllib.error.HTTPError as e:
            last = f"HTTP {e.code}: {e.read()[:200].decode('utf-8', 'replace')}"
            # 4xx other than 429 (bad request / bad voice / billing) will not fix themselves
            if 400 <= e.code < 500 and e.code != 429:
                break
            time.sleep(1.5 * (attempt + 1))
        except Exception as e:  # network hiccup
            last = str(e)
            time.sleep(1.5 * (attempt + 1))
    raise RuntimeError(last or "google tts failed")


async def synth_edge(text, voice, rate, mp3_path):
    import edge_tts
    comm = edge_tts.Communicate(text, voice=voice, rate=rate, boundary="WordBoundary")
    words = []
    with open(mp3_path, "wb") as f:
        async for chunk in comm.stream():
            if chunk["type"] == "audio":
                f.write(chunk["data"])
            elif chunk["type"] == "WordBoundary":
                s = chunk["offset"] / 1e7
                d = chunk["duration"] / 1e7
                words.append({"text": chunk["text"], "start": round(s, 3), "end": round(s + d, 3)})
    if os.path.getsize(mp3_path) < 1000:
        raise RuntimeError("empty audio")
    return words


def apply_pronounce(text, pronounce):
    """Apply run.json `pronounce` respellings ({display: spoken}) to the TTS input only.

    Returns (spoken_text, spans): spans[i] = (first, end) token index in spoken_text for display token i,
    so the display copy (`AI`) keeps its timings and subtitles/kinetic text stay unchanged."""
    if not pronounce:
        return text, None
    tokens = text.split()
    spoken, spans = [], []
    for tok in tokens:
        out = tok
        for k, v in pronounce.items():
            out = re.sub(r"(?<!\w)" + re.escape(k) + r"(?!\w)", v, out)
        parts = out.split()
        spans.append((len(spoken), len(spoken) + len(parts)))
        spoken.extend(parts)
    return " ".join(spoken), spans


def fold_words(display_tokens, spoken_words, spans):
    """Map spoken-token timings back onto the display tokens."""
    out = []
    for tok, (a, b) in zip(display_tokens, spans):
        if b <= a:
            continue
        out.append({"text": tok, "start": spoken_words[a]["start"], "end": spoken_words[b - 1]["end"]})
    return out


def synth_beat(beat, cfg, vdir):
    mp3 = os.path.join(vdir, beat["id"] + ".mp3")
    meta_path = os.path.join(vdir, beat["id"] + ".json")
    lang = cfg.get("lang", "vi-VN")
    pronounce = cfg.get("pronounce") or {}
    psig = hashlib.sha1(json.dumps(pronounce, sort_keys=True, ensure_ascii=False).encode("utf-8")).hexdigest()[:8]
    spoken_text, _ = apply_pronounce(beat["text"], pronounce)
    text_sig = hashlib.sha1(spoken_text.encode("utf-8")).hexdigest()[:8]
    engine_sig = f"{cfg.get('tts_engine', 'google')}:{cfg['voice']}:{cfg.get('rate', '1.0')}:{lang}:{psig}"
    if os.path.exists(meta_path) and os.path.exists(mp3) and os.path.getsize(mp3) > 1000:
        info = json.load(open(meta_path, encoding="utf-8"))
        if info.get("sig") == engine_sig and info.get("text_sig", text_sig) == text_sig:
            return info
    words = None
    used = None
    if cfg.get("tts_engine", "google") == "google":
        for voice in [cfg["voice"], cfg.get("voice_fallback")]:
            if not voice:
                continue
            try:
                words = synth_google(spoken_text, voice, lang, cfg.get("rate", "1.0"), mp3)
                used = "google-tts:" + voice
                break
            except Exception as e:
                print(f"  google retry {beat['id']} {voice}: {str(e)[:120]}", flush=True)
    if used is None:
        for attempt in range(6):
            if attempt % 2 == 0:
                voice = cfg.get("edge_voice") or "vi-VN-HoaiMyNeural"
            else:
                voice = cfg.get("edge_voice_alt") or "vi-VN-NamMinhNeural"
            try:
                words = asyncio.run(synth_edge(spoken_text, voice, cfg.get("edge_rate", "+0%"), mp3))
                used = "edge-tts:" + voice
                break
            except Exception as e:
                print(f"  edge retry {beat['id']} {voice} attempt {attempt + 1}: {str(e)[:90]}", flush=True)
                time.sleep(1.5)
    if used is None:
        from gtts import gTTS
        gTTS(spoken_text, lang=lang.split("-")[0]).save(mp3)
        used = "gtts"
        words = []
    info = {"id": beat["id"], "engine": used, "sig": engine_sig, "text_sig": text_sig, "mp3": mp3, "words": words, "fresh": True}
    json.dump(info, open(meta_path, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    return info

def bump_usage(out_dir, chars):
    path = os.path.join(out_dir, "tts_usage.json")
    usage = json.load(open(path, encoding="utf-8")) if os.path.exists(path) else {"runs": 0, "chars": 0, "by_engine": {}}
    if not usage.get("_run_marked"):
        usage["runs"] += 1
        usage["_run_marked"] = True
    usage["chars"] += chars
    json.dump(usage, open(path, "w", encoding="utf-8"), indent=1)


def to_wav(mp3, wav):
    subprocess.run([runlib.find_ffmpeg(), "-y", "-loglevel", "error", "-i", mp3, "-ar", str(SR), "-ac", "2",
                    "-af", "aresample=async=1:first_pts=0", wav], check=True)


def read_wav_frames(path):
    with wave.open(path, "rb") as w:
        assert w.getframerate() == SR and w.getnchannels() == 2 and w.getsampwidth() == 2, path
        return w.readframes(w.getnframes())


def wav_duration(path):
    with wave.open(path, "rb") as w:
        return w.getnframes() / w.getframerate()


def estimate_word_times(text, dur):
    """Distribute word timings across the clip proportionally to syllable length."""
    toks = text.split()
    weights = [max(1, len("".join(ch for ch in t if ch.isalpha()))) for t in toks]
    total = sum(weights) or 1
    lead = min(0.12, dur * 0.03)
    usable = max(0.2, dur - lead - 0.18)
    cur = lead
    out = []
    for t, wgt in zip(toks, weights):
        d = usable * wgt / total
        out.append({"text": t, "start": round(cur, 3), "end": round(cur + d, 3)})
        cur += d
    return out


def main():
    run_id, _rest = runlib.pop_run_arg(sys.argv[1:])
    rid, p, run_cfg, cfg = runlib.load_run(run_id)
    out_dir, vdir = p["01_script"], p["voice_cache"]
    os.makedirs(out_dir, exist_ok=True)
    os.makedirs(vdir, exist_ok=True)
    beats = cfg["beats"]
    speed = float(run_cfg.get("speed", 1.0))
    timeline = []
    b0 = beats[0]
    timeline.append({"id": b0["id"], "scene": b0["scene"], "start": 0.0, "end": float(cfg["intro_hold"]),
                     "text": "", "words": []})
    cursor = float(cfg["intro_hold"])
    for beat in beats[1:]:
        entry = {"id": beat["id"], "scene": beat["scene"], "text": beat["text"], "words": []}
        if beat["text"]:
            print("TTS", beat["id"], flush=True)
            info = synth_beat(beat, run_cfg, vdir)
            if info.get("fresh"):
                bump_usage(out_dir, len(beat["text"]))
                info["fresh"] = False
            wav = os.path.join(vdir, beat["id"] + ".wav")
            to_wav(info["mp3"], wav)
            dur = wav_duration(wav)
            start = cursor
            entry["start"] = round(start, 3)
            entry["end"] = round(start + dur, 3)
            entry["wav"] = wav
            entry["engine"] = info.get("engine")
            pronounce = run_cfg.get("pronounce") or {}
            spoken_text, spans = apply_pronounce(beat["text"], pronounce)
            display_tokens = beat["text"].split()
            spoken_tokens = spoken_text.split()
            words = info["words"]
            if not words or len(words) != len(spoken_tokens):
                words = estimate_word_times(spoken_text, dur)
            if spans:
                words = fold_words(display_tokens, words, spans)
            entry["words"] = [{"text": w["text"], "start": round(start + w["start"], 3),
                               "end": round(start + w["end"], 3)} for w in words]
            cursor = entry["end"] + float(beat.get("gap", 0.6))
        else:
            dur = float(cfg["outro_hold"])
            entry["start"] = round(cursor, 3)
            entry["end"] = round(cursor + dur, 3)
            cursor = entry["end"]
        timeline.append(entry)
    total = cursor

    # combined voice track (natural speed)
    voice_wav = os.path.join(out_dir, "voice.wav")
    with wave.open(voice_wav, "wb") as out:
        out.setnchannels(2)
        out.setsampwidth(2)
        out.setframerate(SR)
        pos = 0.0
        for entry in timeline:
            if entry.get("wav"):
                gap = entry["start"] - pos
                if gap > 0.001:
                    out.writeframes(b"\x00" * (int(round(gap * SR)) * 4))
                frames = read_wav_frames(entry["wav"])
                out.writeframes(frames)
                pos = entry["start"] + len(frames) / 4 / SR
        tail = total - pos
        if tail > 0.001:
            out.writeframes(b"\x00" * (int(round(tail * SR)) * 4))

    out_tl = {
        "title": cfg["title"],
        "duration": round(total, 3),
        "speed": speed,
        "beats": [{k: v for k, v in e.items() if k != "wav"} for e in timeline],
    }
    json.dump(out_tl, open(os.path.join(out_dir, "timeline.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)

    # SRT captions already scaled to final (sped-up) playback
    def ts(s):
        ms = int(round(s * 1000))
        h, ms = divmod(ms, 3600000)
        m, ms = divmod(ms, 60000)
        sec, ms = divmod(ms, 1000)
        return f"{h:02d}:{m:02d}:{sec:02d},{ms:03d}"

    cues = []
    for entry in timeline:
        ws = entry["words"]
        buf = []
        for w in ws:
            buf.append(w)
            punct = w["text"].endswith((".", "!", "?", ",", ";", ":"))
            if len(buf) >= 9 or (punct and len(buf) >= 4):
                cues.append(buf)
                buf = []
        if buf:
            cues.append(buf)
    lines = []
    for i, c in enumerate(cues, 1):
        lines.append(str(i))
        t0 = c[0]["start"] / speed
        t1 = max(c[-1]["end"], c[0]["start"] + 0.5) / speed
        lines.append(f"{ts(t0)} --> {ts(t1)}")
        lines.append(" ".join(w["text"] for w in c))
        lines.append("")
    srt_name = run_cfg.get("subtitle_name") or f"subtitles.{str(run_cfg.get('lang', 'und')).split('-')[0]}.srt"
    open(os.path.join(out_dir, srt_name), "w", encoding="utf-8", newline="\n").write("\n".join(lines))

    engines = {}
    for e in timeline:
        engines[e.get("engine", "none")] = engines.get(e.get("engine", "none"), 0) + 1
    print("TTS engines:", engines)
    print(f"TOTAL natural {total:.2f}s -> final x{speed} = {total / speed:.2f}s ({int(total / speed // 60)}:{total / speed % 60:04.1f})")
    for e in timeline:
        print(f"  {e['id']:>4} {e['scene']:<12} {e['start']:7.2f} -> {e['end']:7.2f}   (final {e['start']/speed:6.1f} -> {e['end']/speed:6.1f})")


if __name__ == "__main__":
    main()
