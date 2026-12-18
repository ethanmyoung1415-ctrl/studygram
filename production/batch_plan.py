"""Offline, fail-closed batch planner. No compute is launched by this module."""
import argparse
import json
from pathlib import Path

def plan(manifest, routes, ids):
    if routes.get('schema') != 1 or routes.get('publication') != 'manual-review-required':
        raise ValueError('Invalid route manifest')
    assignments = routes['lessons']
    lessons = manifest["lessons"] + manifest.get("blood", [])
    by_id = {x["id"]: x for x in lessons}
    if len(by_id) != len(lessons):
        raise ValueError("Duplicate lesson ID")
    if len(set(ids)) != len(ids):
        raise ValueError("Duplicate requested ID")
    jobs = []
    for id in ids:
        item = by_id.get(id)
        if item is None:
            raise ValueError(f"Unknown lesson {id}")
        route = assignments.get(id, {})
        if route.get("state") not in {"queued", "technical-pass"}:
            raise ValueError(f"No assigned renderer route for {id}")
        for key in ("renderer", "composer"):
            value = route.get(key, "")
            if not isinstance(value, str) or not value.startswith("production/") or ".." in value or not value.endswith(".py"):
                raise ValueError(f"Invalid {key} for {id}")
        body = item.get("body")
        if not isinstance(body, list) or not body or not all(isinstance(x, str) and x.strip() for x in body):
            raise ValueError(f"Missing narration source for {id}")
        jobs.extend({"lesson": id, "segment": i, "renderer": route["renderer"], "composer": route["composer"], "route_state": route["state"]} for i in range(len(body)))
    return {"lessons": ids, "include": jobs, "publication": "manual-review-required"}

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("ids", nargs="+")
    args = parser.parse_args()
    root = Path(__file__).resolve().parent
    print(json.dumps(plan(json.loads((root / "upgrade-queue.json").read_text()),
                          json.loads((root / "render-routes.json").read_text()), args.ids)))

if __name__ == "__main__":
    main()
