"""Copy a run's canonical timeline beside the render cut pages it uses.

The renderer serves an external cut page by mounting only the page's own folder, so each
cut keeps a synced timeline.json next to its index.html. Cuts come from the run's run.json.

Run from the workspace root:  python _tools/sync_timeline.py [--run <id>]
"""
import sys
import os
import shutil
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import runlib


def main(argv=None):
    run_id, _rest = runlib.pop_run_arg(list(sys.argv[1:] if argv is None else argv))
    rid, p, run, _script = runlib.load_run(run_id)
    src = os.path.join(p["01_script"], "timeline.json")
    if not os.path.exists(src):
        raise SystemExit(f"missing {src}: run _tools/tts.py first")
    tl = runlib.load_json(src)
    digest = sum(len(b.get("text", "")) for b in tl["beats"])
    cuts = run.get("cuts", [])
    if not cuts:
        raise SystemExit(f"run {rid}: run.json lists no cuts")
    for cut in cuts:
        dst = os.path.join(runlib.ROOT, "stages", "03_render", "references", cut, "timeline.json")
        if not os.path.isdir(os.path.dirname(dst)):
            raise SystemExit(f"unknown cut reference '{cut}': missing {os.path.dirname(dst)}")
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        shutil.copyfile(src, dst)
        print("synced", os.path.relpath(dst, runlib.ROOT),
              f"({len(tl['beats'])} beats, {tl['duration']:.2f}s, {digest} chars)")
    print("ok")


if __name__ == "__main__":
    main()
