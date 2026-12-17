"""Offline narration export; does not launch TTS or publish assets."""
import argparse
import json
from pathlib import Path
from batch_plan import plan

def narration_jobs(manifest, renderer, ids):
    batch = plan(manifest, renderer, ids)
    lessons = {item["id"]: item for item in manifest["lessons"] + manifest.get("blood", [])}
    return [{**job, "text": lessons[job["lesson"]]["body"][job["segment"]]}
            for job in batch["include"]]

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("ids", nargs="+")
    args = parser.parse_args()
    root = Path(__file__).resolve().parent
    jobs = narration_jobs(json.loads((root / "upgrade-queue.json").read_text(encoding="utf-8")),
                          (root / "render_neuro.py").read_text(encoding="utf-8"), args.ids)
    print(json.dumps(jobs, ensure_ascii=False, indent=2))

if __name__ == "__main__":
    main()
