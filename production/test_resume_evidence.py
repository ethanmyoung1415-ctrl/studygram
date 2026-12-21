"""Regression checks for resume evidence. Run: python -m unittest discover -s production -p 'test_resume_evidence.py'."""
import copy
import json
import tempfile
import unittest
from pathlib import Path
from resume_check import can_resume, valid_report, sha256


class ResumeEvidenceTests(unittest.TestCase):
    def setUp(self):
        self.report = dict(schema_version=1, lesson="hearing", frames=120,
                           expected_frames=120, video=dict(width=1080, height=1920,
                           codec="h264", pixel_format="yuv420p"), audio=dict(codec="aac"),
                           decode_pass=True, labels={"cochlea": 60},
                           visual_review="pending", schematic=True)

    def test_valid(self):
        self.assertTrue(valid_report(self.report, "hearing"))

    def test_invalid(self):
        for key, value in [("schema_version", True), ("lesson", "other"),
                           ("frames", True), ("expected_frames", 119),
                           ("video", {}), ("audio", {}), ("decode_pass", False),
                           ("labels", {}), ("labels", {"x": 121}),
                           ("labels", {"x": True}), ("visual_review", "published"),
                           ("schematic", False)]:
            with self.subTest(key=key, value=value):
                report = copy.deepcopy(self.report)
                report[key] = value
                self.assertFalse(valid_report(report, "hearing"))
        for key in self.report:
            report = dict(self.report)
            del report[key]
            self.assertFalse(valid_report(report, "hearing"), key)

    def test_resume_integrity(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            artifacts = {}
            for role in ("master", "captions", "contact_sheet", "validation"):
                path = root / role
                path.write_text(json.dumps(self.report) if role == "validation" else role)
                artifacts[role] = dict(path=role, sha256=sha256(path))
            record = dict(lesson="hearing", input_fingerprint="inputs",
                          state="technical-pass", artifacts=artifacts)
            self.assertTrue(can_resume(record, "hearing", "inputs", root))
            self.assertFalse(can_resume(record, "hearing", "changed", root))
            (root / "validation").write_text('{"placeholder": true}')
            self.assertFalse(can_resume(record, "hearing", "inputs", root))
            artifacts["validation"]["sha256"] = sha256(root / "validation")
            self.assertFalse(can_resume(record, "hearing", "inputs", root))


if __name__ == "__main__":
    unittest.main()
