"""Build stages/01_script/output/events.json from the timeline (one whoosh per beat, except B0).

Run from the workspace root:  python _tools/make_events.py
"""
import json, os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "stages", "01_script", "output")

def main():
    tl = json.load(open(os.path.join(OUT, "timeline.json"), encoding="utf-8"))
    ev = [{"t": round(b["start"] + 0.02, 2), "sfx": "whoosh", "gain": 0.42} for b in tl["beats"] if b["id"] != "B0"]
    json.dump(ev, open(os.path.join(OUT, "events.json"), "w", encoding="utf-8"), indent=1)
    print("events ->", os.path.join("stages", "01_script", "output", "events.json"), f"({len(ev)} events)")

if __name__ == "__main__":
    main()
