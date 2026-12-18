"""Hash explicit render inputs; callers must enumerate all dependencies."""
import hashlib
import json
from pathlib import Path


def fingerprint(root, lesson, route, dependencies, settings):
    root = Path(root).resolve()
    paths = set(dependencies) | {route["renderer"], route["composer"]}
    files = {}
    for name in sorted(paths):
        relative = Path(name)
        if relative.is_absolute() or ".." in relative.parts:
            raise ValueError(f"Unsafe dependency: {name}")
        path = (root / relative).resolve()
        if not path.is_relative_to(root) or not path.is_file():
            raise ValueError(f"Missing or unsafe dependency: {name}")
        digest = hashlib.sha256()
        with path.open("rb") as stream:
            for chunk in iter(lambda: stream.read(1024 * 1024), b""):
                digest.update(chunk)
        files[relative.as_posix()] = digest.hexdigest()
    payload = {
        "schema": 1,
        "lesson": lesson,
        "renderer": route["renderer"],
        "composer": route["composer"],
        "files": files,
        "settings": settings,
    }
    encoded = json.dumps(payload, sort_keys=True, separators=(",", ":"),
                         ensure_ascii=False, allow_nan=False).encode("utf-8")
    return hashlib.sha256(encoded).hexdigest()
