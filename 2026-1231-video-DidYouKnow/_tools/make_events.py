"""Build run/<id>/01_script/events.json from the run timeline (one whoosh per beat, except B0).

Run from the workspace root:  python _tools/make_events.py [--run <id>]
"""
import sys
import json
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import runlib


def main(argv=None):
    run_id, _rest = runlib.pop_run_arg(list(sys.argv[1:] if argv is None else argv))
    rid = runlib.resolve_run(run_id)
    out_dir = runlib.paths(rid)["01_script"]
    tl = runlib.load_json(os.path.join(out_dir, "timeline.json"))
    ev = [{"t": round(b["start"] + 0.02, 2), "sfx": "whoosh", "gain": 0.42}
          for b in tl["beats"] if b["id"] != "B0"]
    dst = os.path.join(out_dir, "events.json")
    json.dump(ev, open(dst, "w", encoding="utf-8"), indent=1)
    print("events ->", os.path.relpath(dst, runlib.ROOT), f"({len(ev)} events)")


if __name__ == "__main__":
    main()
