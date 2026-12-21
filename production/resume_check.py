"""Offline resume gate; technical pass is not publication approval.

Caller supplies a fingerprint of all render inputs (including code, narration,
assets and settings). Missing or changed evidence requires a new render.
"""
import hashlib
import json
from pathlib import Path


def sha256(path):
    digest = hashlib.sha256()
    with Path(path).open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def can_resume(record, lesson, fingerprint, output_root):
    if not isinstance(record, dict) or not fingerprint:
        return False
    if (record.get("lesson") != lesson
            or record.get("input_fingerprint") != fingerprint
            or record.get("state") != "technical-pass"):
        return False
    root = Path(output_root).resolve()
    artifacts = record.get("artifacts")
    if not isinstance(artifacts, dict):
        return False
    for role in ("master", "captions", "contact_sheet", "validation"):
        entry = artifacts.get(role)
        if not isinstance(entry, dict):
            return False
        try:
            path = (root / entry["path"]).resolve()
            if not path.is_relative_to(root) or not path.is_file():
                return False
            if path.stat().st_size == 0 or sha256(path) != entry["sha256"]:
                return False
        except (OSError, KeyError, TypeError, ValueError):
            return False
    # A hash establishes integrity, not that validation evidence is meaningful.
    try:
        report = json.loads((root / artifacts["validation"]["path"]).read_text(encoding="utf-8"))
        if not valid_report(report, lesson):
            return False
    except (OSError, UnicodeError, ValueError, TypeError):
        return False
    return True


def valid_report(report, lesson):
    """Require the versioned technical evidence emitted by compose_neuro."""
    if not isinstance(report, dict):
        return False
    frames = report.get("frames")
    expected = report.get("expected_frames")
    labels = report.get("labels")
    return (
        type(report.get("schema_version")) is int
        and report["schema_version"] == 1
        and report.get("lesson") == lesson
        and type(frames) is int and frames > 0
        and type(expected) is int and frames == expected
        and report.get("video") == {
            "width": 1080, "height": 1920,
            "codec": "h264", "pixel_format": "yuv420p"}
        and report.get("audio") == {"codec": "aac"}
        and report.get("decode_pass") is True
        and isinstance(labels, dict) and bool(labels)
        and all(isinstance(k, str) and bool(k.strip())
                and type(v) is int and 0 < v <= frames
                for k, v in labels.items())
        and report.get("visual_review") in ("pending", "approved")
        and report.get("schematic") is True
    )
