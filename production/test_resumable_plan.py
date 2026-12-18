import tempfile
import unittest
from pathlib import Path
from production.resumable_plan import resumable_plan
from production.resume_check import sha256


class ResumeIntegration(unittest.TestCase):
    def test_mixed_batch_and_invalidation(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "production").mkdir()
            out = root / "out"
            out.mkdir()
            route = {"state": "queued", "renderer": "production/r.py",
                     "composer": "production/c.py"}
            for name in ("r.py", "c.py"):
                (root / "production" / name).write_text(name)
            manifest = {"lessons": [{"id": "a", "body": ["one", "two"]}],
                        "blood": [{"id": "b", "body": ["three"]}]}
            routes = {"schema": 1, "publication": "manual-review-required",
                      "lessons": {"a": route, "b": route}}
            inputs = {key: {"dependencies": [], "settings": {"fps": 30}}
                      for key in ("a", "b")}
            records = {}
            def run():
                return resumable_plan(manifest, routes, ["a", "b"],
                                      root, out, records, inputs)
            first = run()
            self.assertEqual(len(first["include"]), 3)
            artifacts = {}
            for role in ("master", "captions", "contact_sheet", "validation"):
                path = out / role
                path.write_text(role)
                artifacts[role] = {"path": role, "sha256": sha256(path)}
            records["a"] = {"lesson": "a", "state": "technical-pass",
                            "input_fingerprint": first["decisions"]["a"]["input_fingerprint"],
                            "artifacts": artifacts}
            second = run()
            self.assertEqual(second["decisions"]["a"]["action"], "reuse")
            self.assertEqual([j["lesson"] for j in second["include"]], ["b"])
            self.assertEqual(second["publication"], "manual-review-required")
            (out / "master").unlink()
            self.assertEqual(len(run()["include"]), 3)
            (out / "master").write_text("master")
            inputs["a"]["settings"]["fps"] = 60
            self.assertEqual(len(run()["include"]), 3)
            inputs["a"]["settings"]["fps"] = 30
            self.assertEqual(len(run()["include"]), 1)
            (root / "production" / "r.py").write_text("changed")
            self.assertEqual(len(run()["include"]), 3)


if __name__ == "__main__":
    unittest.main()
