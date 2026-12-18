"""Run from repository root: python -m unittest discover -s production -p test_batch_plan.py."""
import unittest
from batch_plan import plan

class BatchPlanTests(unittest.TestCase):
    def setUp(self):
        self.manifest = {"lessons": [{"id": "1", "body": ["one", "two", "three", "four"]}], "blood": [{"id": "101"}]}
        self.route = {"renderer": "production/render.py", "composer": "production/compose.py", "state": "queued"}
        self.renderer = {"schema": 1, "publication": "manual-review-required", "lessons": {"1": self.route, "101": self.route}}

    def test_variable_segments(self):
        result = plan(self.manifest, self.renderer, ["1"])
        self.assertEqual(result["include"], [{"lesson": "1", "segment": i, "renderer": self.route["renderer"], "composer": self.route["composer"], "route_state": "queued"} for i in range(4)])
        self.assertEqual(result["publication"], "manual-review-required")

    def test_missing_narration(self):
        with self.assertRaisesRegex(ValueError, "Missing narration"):
            plan(self.manifest, self.renderer, ["101"])

    def test_unknown_id(self):
        with self.assertRaisesRegex(ValueError, "Unknown lesson"):
            plan(self.manifest, self.renderer, ["999"])

    def test_missing_route(self):
        with self.assertRaisesRegex(ValueError, "No assigned renderer route"):
            plan(self.manifest, dict(self.renderer, lessons={}), ["1"])

    def test_invalid_path(self):
        self.route["renderer"] = "../bad.py"
        with self.assertRaisesRegex(ValueError, "Invalid renderer"):
            plan(self.manifest, self.renderer, ["1"])

    def test_duplicate_request(self):
        with self.assertRaisesRegex(ValueError, "Duplicate requested"):
            plan(self.manifest, self.renderer, ["1", "1"])

    def test_duplicate_manifest(self):
        self.manifest["blood"].append(self.manifest["lessons"][0])
        with self.assertRaisesRegex(ValueError, "Duplicate lesson"):
            plan(self.manifest, self.renderer, ["1"])

if __name__ == "__main__":
    unittest.main()
