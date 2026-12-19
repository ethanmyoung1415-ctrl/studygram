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
    # Legacy or malformed reports must be regenerated, not silently reused.
    try:
        report = json.loads(path.read_text(encoding="utf-8"))
        if not isinstance(report, dict):
            return False
        if (report.get("schema") != 1 or report.get("lesson") != lesson
                or report.get("input_fingerprint") != fingerprint
                or report.get("passed") is not True):
            return False
        checks = report.get("checks")
        if not isinstance(checks, dict) or not all(
            checks.get(key) is True for key in
            ("video_decode", "audio_decode", "mobile_encoding",
             "caption_alignment", "contact_sheet")
        ):
            return False
        hashes = report.get("artifact_hashes")
        if not isinstance(hashes, dict) or any(
            hashes.get(role) != artifacts[role]["sha256"]
            for role in ("master", "captions", "contact_sheet")
        ):
            return False
    except (OSError, ValueError, TypeError, KeyError):
        return False
    return True
