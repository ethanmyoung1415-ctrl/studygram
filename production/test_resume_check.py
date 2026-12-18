"""Regression cases for the artifact-backed resume gate."""
import tempfile
import unittest
from pathlib import Path
from production.resume_check import can_resume, sha256


class ResumeTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name) / "output"
        self.root.mkdir()
        self.record = {"lesson": 2, "input_fingerprint": "abc",
                       "state": "technical-pass", "artifacts": {}}
        for role in ("master", "captions", "contact_sheet", "validation"):
            path = self.root / role
            path.write_bytes(role.encode())
            self.record["artifacts"][role] = {"path": role, "sha256": sha256(path)}

    def check(self):
        return can_resume(self.record, 2, "abc", self.root)

    def test_valid(self):
        self.assertTrue(self.check())

    def test_missing(self):
        (self.root / "master").unlink()
        self.assertFalse(self.check())

    def test_changed(self):
        (self.root / "captions").write_bytes(b"changed")
        self.assertFalse(self.check())

    def test_empty(self):
        path = self.root / "master"
        path.write_bytes(b"")
        self.record["artifacts"]["master"]["sha256"] = sha256(path)
        self.assertFalse(self.check())

    def test_stale_inputs(self):
        self.assertFalse(can_resume(self.record, 2, "new", self.root))

    def test_wrong_lesson(self):
        self.assertFalse(can_resume(self.record, 3, "abc", self.root))

    def test_unvalidated(self):
        self.record["state"] = "queued"
        self.assertFalse(self.check())

    def test_escape(self):
        outside = self.root.parent / "outside"
        outside.write_bytes(b"outside")
        self.record["artifacts"]["master"] = {
            "path": "../outside", "sha256": sha256(outside)}
        self.assertFalse(self.check())

    def test_missing_role(self):
        del self.record["artifacts"]["validation"]
        self.assertFalse(self.check())


if __name__ == "__main__":
    unittest.main()
