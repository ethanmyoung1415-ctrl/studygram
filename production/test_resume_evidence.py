"""Regression tests for structured resume evidence (not real media QA)."""
import hashlib
import json
import tempfile
import unittest
from pathlib import Path
from production.resume_check import can_resume

class ResumeEvidenceTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.record = dict(lesson="pilot", input_fingerprint="abc", state="technical-pass", artifacts={})
        for role in ("master", "captions", "contact_sheet"):
            self.write(role, role.encode())
        self.report = dict(schema=1, lesson="pilot", input_fingerprint="abc", passed=True,
            checks=dict.fromkeys(("video_decode","audio_decode","mobile_encoding","caption_alignment","contact_sheet"), True),
            artifact_hashes={k:v["sha256"] for k,v in self.record["artifacts"].items()})
    def write(self, role, data):
        (self.root / role).write_bytes(data)
        self.record["artifacts"][role] = dict(path=role, sha256=hashlib.sha256(data).hexdigest())
    def check(self):
        self.write("validation", json.dumps(self.report).encode())
        return can_resume(self.record, "pilot", "abc", self.root)
    def test_valid(self):
        self.assertTrue(self.check())
    def test_failed_checks(self):
        for key in self.report["checks"]:
            with self.subTest(key=key):
                self.report["checks"][key] = False
                self.assertFalse(self.check())
                self.report["checks"][key] = True
    def test_changed_media(self):
        self.write("master", b"changed")
        self.assertFalse(self.check())
    def test_wrong_fingerprint(self):
        self.report["input_fingerprint"] = "old"
        self.assertFalse(self.check())
    def test_malformed(self):
        self.write("validation", b"not JSON")
        self.assertFalse(can_resume(self.record, "pilot", "abc", self.root))
    def test_legacy(self):
        self.report = {"passed": True}
        self.assertFalse(self.check())

if __name__ == "__main__":
    unittest.main()
