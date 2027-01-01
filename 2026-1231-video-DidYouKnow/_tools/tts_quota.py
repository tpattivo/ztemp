#!/usr/bin/env python3
"""Check the Google Cloud TTS API key and report character usage / quota status.

Google Cloud Text-to-Speech does not expose remaining monthly quota to a bare API key
(quota is per GCP project and only readable via OAuth / Cloud Console / Cloud Monitoring),
so this script verifies the key with the voices endpoint, runs one tiny synthesis probe,
and tracks our own character usage against the documented free tier.
"""
import base64
import json
import os
import urllib.error
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def load_key():
    path = os.path.join(ROOT, "setup", ".env")
    if not os.path.exists(path):
        return None
    for line in open(path, encoding="utf-8"):
        if line.strip().startswith("GOOGLE_TTS_API_KEY="):
            return line.split("=", 1)[1].strip()
    return None


def api(method, path, key, body=None):
    url = f"https://texttospeech.googleapis.com/v1/{path}?key={key}"
    data = json.dumps(body).encode() if body else None
    req = urllib.request.Request(url, data=data, headers={"Content-Type": "application/json"} if data else {})
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            return r.status, json.load(r)
    except urllib.error.HTTPError as e:
        return e.code, e.read().decode("utf-8", "replace")[:400]


def main():
    key = load_key()
    if not key:
        print("NO KEY: put GOOGLE_TTS_API_KEY=... in setup/.env")
        return 1
    print(f"API key: present ({len(key)} chars, {key[:6]}…{key[-4:]})")

    status, voices = api("GET", "voices", key)
    if status != 200:
        print(f"voices endpoint -> HTTP {status}: {voices}")
        return 1
    vi = [v["name"] for v in voices.get("voices", []) if v["languageCodes"][0].startswith("vi-VN")]
    print(f"key valid ✓  Vietnamese voices available: {len(vi)} (Chirp3-HD: {sum('Chirp3' in v for v in vi)})")

    cfg = json.load(open(os.path.join(ROOT, "stages", "01_script", "script.json"), encoding="utf-8"))
    voice = cfg["voice"]
    body = {
        "input": {"text": "Xin chào."},
        "voice": {"languageCode": "vi-VN", "name": voice},
        "audioConfig": {"audioEncoding": "MP3", "speakingRate": 1.0},
    }
    status, res = api("POST", "text:synthesize", key, body)
    if status != 200:
        print(f"synthesis probe ({voice}) -> HTTP {status}: {res}")
        return 1
    nbytes = len(base64.b64decode(res["audioContent"]))
    print(f"synthesis probe ✓  {voice}: {nbytes} bytes audio for 10 chars")

    chars = sum(len(b["text"]) for b in cfg["beats"])
    print(f"this script: {chars} chars per full narration run")
    print("documented free tier (standard Cloud TTS pricing, per month): 1,000,000 chars for Chirp3-HD/Neural2;")
    print(f"one run uses ≈ {chars / 10000:.2f}% of that allowance; remaining quota is not queryable with an API key.")
    usage_path = os.path.join(ROOT, "stages", "01_script", "output", "tts_usage.json")
    usage = json.load(open(usage_path, encoding="utf-8")) if os.path.exists(usage_path) else {"runs": 0, "chars": 0}
    print(f"local ledger: {usage['runs']} runs, {usage['chars']} chars synthesized so far (tracked by tts.py)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
