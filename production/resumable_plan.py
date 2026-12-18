"""Offline preflight; never launches rendering or grants publication approval."""
from production.batch_plan import plan
from production.render_fingerprint import fingerprint
from production.resume_check import can_resume


def resumable_plan(manifest, routes, ids, root, output_root, records, inputs):
    """Inputs maps lesson IDs to explicit dependencies and render settings."""
    batch = plan(manifest, routes, ids)
    lessons = {item["id"]: item for item in
               manifest["lessons"] + manifest.get("blood", [])}
    decisions = {}
    for lesson_id in ids:
        config = inputs[lesson_id]
        digest = fingerprint(root, lessons[lesson_id],
                             routes["lessons"][lesson_id],
                             config["dependencies"], config["settings"])
        skip = can_resume(records.get(lesson_id), lesson_id, digest, output_root)
        decisions[lesson_id] = {
            "input_fingerprint": digest,
            "action": "reuse" if skip else "render",
        }
    batch["decisions"] = decisions
    batch["include"] = [dict(job, input_fingerprint=decisions[job["lesson"]]["input_fingerprint"])
                        for job in batch["include"]
                        if decisions[job["lesson"]]["action"] == "render"]
    return batch
