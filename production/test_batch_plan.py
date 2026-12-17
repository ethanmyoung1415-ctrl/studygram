"""Run from repository root: python -m unittest discover -s production -p test_batch_plan.py."""
import unittest
from batch_plan import plan

class BatchPlanTests(unittest.TestCase):
    def setUp(self):
        self.manifest = {"lessons": [{"id": "1", "body": ["one", "two", "three", "four"]}], "blood": [{"id": "101"}]}
        self.renderer = 'if lesson == "1": pass\nif lesson == "101": pass'

    def test_variable_segments(self):
        result = plan(self.manifest, self.renderer, ["1"])
        self.assertEqual(result["include"], [{"lesson": "1", "segment": i} for i in range(4)])
        self.assertEqual(result["publication"], "manual-review-required")

    def test_missing_narration(self):
        with self.assertRaisesRegex(ValueError, "Missing narration"):
            plan(self.manifest, self.renderer, ["101"])

    def test_unknown_id(self):
        with self.assertRaisesRegex(ValueError, "Unknown lesson"):
            plan(self.manifest, self.renderer, ["999"])

    def test_missing_route(self):
        with self.assertRaisesRegex(ValueError, "No verified renderer route"):
            plan(self.manifest, "pass", ["1"])

    def test_duplicate_request(self):
        with self.assertRaisesRegex(ValueError, "Duplicate requested"):
            plan(self.manifest, self.renderer, ["1", "1"])

    def test_duplicate_manifest(self):
        self.manifest["blood"].append(self.manifest["lessons"][0])
        with self.assertRaisesRegex(ValueError, "Duplicate lesson"):
            plan(self.manifest, self.renderer, ["1"])

if __name__ == "__main__":
    unittest.main()
