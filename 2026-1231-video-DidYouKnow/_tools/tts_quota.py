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
import sys
import urllib.error
import urllib.request

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import runlib

try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass
ROOT = runlib.ROOT


def load_key():
    return runlib.load_env().get("GOOGLE_TTS_API_KEY")


def api(method, path, key, body=None):
    url = f"https://texttospeech.googleapis.com/v1/{path}?key={key}"
    data = json.dumps(body).encode() if body else None
    req = urllib.request.Request(url, data=data, headers={"Content-Type": "application/json"} if data else {})
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            return r.status, json.load(r)
    except urllib.error.HTTPError as e:
        return e.code, e.read().decode("utf-8", "replace")[:400]


def main(argv=None):
    run_id, _rest = runlib.pop_run_arg(list(argv if argv is not None else sys.argv[1:]))
    rid, paths, run_cfg, script_cfg = runlib.load_run(run_id)
    key = load_key()
    if not key:
        print("NO KEY: put GOOGLE_TTS_API_KEY=... in setup/.env")
        return 1
    print(f"API key: present ({len(key)} chars)")

    status, voices = api("GET", "voices", key)
    if status != 200:
        print(f"voices endpoint -> HTTP {status}: {voices}")
        return 1
    lang = "vi-VN"
    cfg_run = os.path.join(paths["run"], "run.json")
    if os.path.exists(cfg_run):
        lang = json.load(open(cfg_run, encoding="utf-8")).get("lang", "vi-VN")
    pref = lang.split("-")[0]
    langs = [v["name"] for v in voices.get("voices", []) if v["languageCodes"][0].startswith(pref)]
    print(f"key valid ✓  voices for {lang}: {len(langs)} (Chirp3-HD: {sum('Chirp3' in v for v in langs)})")

    cfg = script_cfg
    voice = run_cfg["voice"]
    lang = run_cfg.get("lang", "vi-VN")
    body = {
        "input": {"text": "Xin chào."},
        "voice": {"languageCode": lang, "name": voice},
        "audioConfig": {"audioEncoding": "MP3", "speakingRate": 1.0},
    }
    status, res = api("POST", "text:synthesize", key, body)
    if status != 200:
        print(f"synthesis probe ({voice}) -> HTTP {status}: {res}")
        return 1
    nbytes = len(base64.b64decode(res["audioContent"]))
    print(f"synthesis probe ✓  {voice}: {nbytes} bytes audio for 10 chars")

    chars = sum(len(b["text"]) for b in cfg["beats"])
    print(f"run {rid}: {chars} chars per full narration run")
    print("documented free tier (standard Cloud TTS pricing, per month): 1,000,000 chars for Chirp3-HD/Neural2;")
    print(f"one run uses ≈ {chars / 10000:.2f}% of that allowance; remaining quota is not queryable with an API key.")
    usage_path = os.path.join(paths["01_script"], "tts_usage.json")
    usage = json.load(open(usage_path, encoding="utf-8")) if os.path.exists(usage_path) else {"runs": 0, "chars": 0}
    print(f"local ledger: {usage['runs']} runs, {usage['chars']} chars synthesized so far (tracked by tts.py)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
