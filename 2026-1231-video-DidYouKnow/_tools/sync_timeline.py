"""Copy the canonical timeline (stages/01_script/output/timeline.json) beside both render cuts.

The renderer serves an external cut page by mounting only the page's own folder, so each
cut keeps a synced timeline.json next to its index.html.

Run from the workspace root:  python _tools/sync_timeline.py
"""
import json, os, shutil

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "stages", "01_script", "output", "timeline.json")
DESTS = [
    os.path.join(ROOT, "stages", "03_render", "references", "main", "timeline.json"),
    os.path.join(ROOT, "stages", "03_render", "references", "vintage-collage", "timeline.json"),
]

def main():
    if not os.path.exists(SRC):
        raise SystemExit(f"missing {SRC}: run _tools/tts.py first")
    tl = json.load(open(SRC, encoding="utf-8"))
    digest = sum(len(b.get("text", "")) for b in tl["beats"])
    for dst in DESTS:
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        shutil.copyfile(SRC, dst)
        print("synced", os.path.relpath(dst, ROOT), f"({len(tl['beats'])} beats, {tl['duration']:.2f}s, {digest} chars)")
    print("ok")

if __name__ == "__main__":
    main()
