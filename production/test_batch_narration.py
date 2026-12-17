"""Offline regression tests for manifest-driven narration."""
import unittest
from batch_narration import narration_jobs

class NarrationTests(unittest.TestCase):
    def setUp(self):
        self.manifest = {"lessons": [{"id": "1", "body": ["First", "Second"]}, {"id": "3", "body": ["Third"]}], "blood": [{"id": "101"}]}
        self.renderer = 'if lesson == "1": pass\nif lesson == "3": pass\nif lesson == "101": pass'

    def test_requested_order_and_exact_text(self):
        self.assertEqual(narration_jobs(self.manifest, self.renderer, ["3", "1"]), [
            {"lesson": "3", "segment": 0, "text": "Third"},
            {"lesson": "1", "segment": 0, "text": "First"},
            {"lesson": "1", "segment": 1, "text": "Second"}])

    def test_missing_source_rejects_entire_batch(self):
        with self.assertRaisesRegex(ValueError, "Missing narration"):
            narration_jobs(self.manifest, self.renderer, ["1", "101"])

    def test_blank_segment(self):
        self.manifest["lessons"][0]["body"][1] = " "
        with self.assertRaisesRegex(ValueError, "Missing narration"):
            narration_jobs(self.manifest, self.renderer, ["1"])

if __name__ == "__main__":
    unittest.main()
