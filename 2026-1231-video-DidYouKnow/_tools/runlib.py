#!/usr/bin/env python3
"""Shared helpers for run folders and machine-level tool paths.

Every run lives in `run/<YYMMDD-short-desc>/` and owns `run.json` (its parameters: language,
voice, speed, cuts, output specs) plus `script.json`, `sources.md` and its stage folders.

Run from the workspace root:
    python -I _tools/runlib.py --run 270101-vi-1p25x-main-vintage --speed
    python -I _tools/runlib.py --ffmpeg-dir

ffmpeg/ffprobe resolve portably: environment variable FFMPEG_BIN / FFPROBE_BIN, then the same
key in setup/.env.local (untracked, machine-specific), then setup/.env, then PATH.
"""
import json
import os
import shutil
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RUNS = os.path.join(ROOT, "run")
STAGES = ("01_script", "02_audio", "03_render", "04_deliver")


def _parse_env_file(path):
    env = {}
    if not os.path.exists(path):
        return env
    for line in open(path, encoding="utf-8"):
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        k, v = line.split("=", 1)
        env[k.strip()] = v.strip().strip('"').strip("'")
    return env


def load_env():
    """Setup env: tracked setup/.env, then untracked machine overrides setup/.env.local."""
    env = _parse_env_file(os.path.join(ROOT, "setup", ".env"))
    env.update(_parse_env_file(os.path.join(ROOT, "setup", ".env.local")))
    return env


def _resolve_binary(env_key, name):
    val = os.environ.get(env_key) or load_env().get(env_key)
    if val:
        path = val if os.path.isabs(val) else os.path.join(ROOT, val)
        if os.path.exists(path):
            return path
        raise RuntimeError(f"{env_key} points to a missing file: {val}")
    found = shutil.which(name)
    if found:
        return found
    raise RuntimeError(
        f"{name} not found. Install ffmpeg and put it on PATH, or set {env_key}=/path/to/{name} "
        f"in setup/.env.local (untracked, machine-specific) or in the environment. "
        f"See _shared/tooling.md."
    )


def find_ffmpeg():
    return _resolve_binary("FFMPEG_BIN", "ffmpeg")


def find_ffprobe():
    return _resolve_binary("FFPROBE_BIN", "ffprobe")


def list_runs():
    if not os.path.isdir(RUNS):
        return []
    return sorted(
        d for d in os.listdir(RUNS)
        if os.path.isfile(os.path.join(RUNS, d, "run.json"))
    )


def pop_run_arg(argv):
    """Remove `--run ID` / `--run=ID` from argv; return (run_id or None, remaining argv)."""
    out, run_id = [], None
    i = 0
    while i < len(argv):
        a = argv[i]
        if a == "--run":
            if i + 1 >= len(argv):
                raise SystemExit("--run needs a run id")
            run_id = argv[i + 1]
            i += 2
            continue
        if a.startswith("--run="):
            run_id = a.split("=", 1)[1]
            i += 1
            continue
        out.append(a)
        i += 1
    return run_id, out


def resolve_run(run_id=None):
    """Return the run id. Explicit --run/env first; else the single run; else list choices."""
    run_id = run_id or os.environ.get("RUN_ID") or os.environ.get("RUN")
    if run_id:
        if not os.path.isfile(os.path.join(RUNS, run_id, "run.json")):
            raise SystemExit(f"unknown run '{run_id}'. Available: {', '.join(list_runs()) or '(none)'}")
        return run_id
    runs = list_runs()
    if len(runs) == 1:
        return runs[0]
    if not runs:
        raise SystemExit("no runs found under run/: create one from _templates/run/ first")
    raise SystemExit(f"multiple runs exist; pass --run <id> (or RUN_ID=...). Available: {', '.join(runs)}")


def paths(run_id):
    base = os.path.join(RUNS, run_id)
    return {
        "root": ROOT,
        "run": base,
        "01_script": os.path.join(base, "01_script"),
        "02_audio": os.path.join(base, "02_audio"),
        "03_render": os.path.join(base, "03_render"),
        "04_deliver": os.path.join(base, "04_deliver"),
        "out": os.path.join(base, "out"),
        "cache": os.path.join(base, "01_script", "cache"),
        "voice_cache": os.path.join(base, "01_script", "cache", "voice"),
    }


def load_json(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def load_run(run_id=None):
    rid = resolve_run(run_id)
    p = paths(rid)
    run = load_json(os.path.join(p["run"], "run.json"))
    script = load_json(os.path.join(p["run"], "script.json"))
    return rid, p, run, script


def timeline_duration(run_id):
    rid = resolve_run(run_id)
    tl_path = os.path.join(paths(rid)["01_script"], "timeline.json")
    if not os.path.exists(tl_path):
        raise SystemExit(f"missing {os.path.relpath(tl_path, ROOT)}: run 01_script first")
    return float(load_json(tl_path)["duration"])


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    run_id, rest = pop_run_arg(argv)
    opts = set(rest)

    if "--ffmpeg" in opts:
        print(find_ffmpeg())
        return 0
    if "--ffprobe" in opts:
        print(find_ffprobe())
        return 0
    if "--ffmpeg-dir" in opts:
        print(os.path.dirname(find_ffmpeg()))
        return 0
    if "--list" in opts:
        print("\n".join(list_runs()))
        return 0

    rid, _, run, _ = load_run(run_id)
    speed = float(run.get("speed", 1.0))
    out_cfg = run.get("output", {})
    final_fps = float(out_cfg.get("fps", 30))
    preview = run.get("preview", {})
    preview_natural = float(preview.get("natural_fps", 12))
    music = run.get("music", {})
    values = {
        "--run-id": rid,
        "--speed": f"{speed:g}",
        "--target-duration": f"{run.get('target_duration_s', '')}",
        "--final-fps": f"{final_fps:g}",
        "--capture-fps": f"{final_fps / speed:g}",
        "--preview-capture-fps": f"{preview_natural:g}",
        "--preview-fps": f"{preview_natural * speed:g}",
        "--preview-scale": f"{float(preview.get('scale', 0.444)):g}",
        "--subtitle-name": run.get("subtitle_name", ""),
        "--bgm-gain": f"{music.get('bgm_gain', 0.62)}",
        "--duck-db": f"{music.get('duck_db', -6.5)}",
        "--width": f"{out_cfg.get('width', 1920)}",
        "--height": f"{out_cfg.get('height', 1080)}",
    }
    for opt, val in values.items():
        if opt in opts:
            print(val)
            return 0
    if "--deliverable" in rest:
        cut = rest[rest.index("--deliverable") + 1]
        print(run.get("deliverables", {})[cut])
        return 0
    if "--poster" in rest:
        cut = rest[rest.index("--poster") + 1]
        print(run.get("posters", {})[cut])
        return 0
    if "--timeline-duration" in opts:
        print(f"{timeline_duration(rid):.3f}")
        return 0
    if "--cuts" in opts:
        print(" ".join(run.get("cuts", [])))
        return 0
    print(json.dumps(run, ensure_ascii=False, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
