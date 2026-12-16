"""Offline, fail-closed batch planner. No compute is launched by this module."""
import argparse
import ast
import json
from pathlib import Path

def plan(manifest, renderer, ids):
    tree = ast.parse(renderer)
    routes = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Compare) and isinstance(node.left, ast.Name) and node.left.id == "lesson":
            if len(node.ops) == 1 and isinstance(node.ops[0], ast.Eq):
                value = node.comparators[0]
                if isinstance(value, ast.Constant) and isinstance(value.value, str):
                    routes.add(value.value)
    # Lesson 5 is the existing explicit synapse pilot's fallback.
    routes.add("5")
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
        if id not in routes:
            raise ValueError(f"No verified renderer route for {id}")
        body = item.get("body")
        if not isinstance(body, list) or not body or not all(isinstance(x, str) and x.strip() for x in body):
            raise ValueError(f"Missing narration source for {id}")
        jobs.extend({"lesson": id, "segment": i} for i in range(len(body)))
    return {"lessons": ids, "include": jobs, "publication": "manual-review-required"}

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("ids", nargs="+")
    args = parser.parse_args()
    root = Path(__file__).resolve().parent
    print(json.dumps(plan(json.loads((root / "upgrade-queue.json").read_text()),
                          (root / "render_neuro.py").read_text(), args.ids)))

if __name__ == "__main__":
    main()
