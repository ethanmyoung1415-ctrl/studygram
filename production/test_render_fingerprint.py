import tempfile
import unittest
from pathlib import Path
from production.render_fingerprint import fingerprint


class FingerprintTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.route = {"renderer": "render.py", "composer": "compose.py"}
        for name in ("render.py", "compose.py", "asset", "voice"):
            (self.root / name).write_text(name)

    def digest(self, lesson=None, route=None, deps=None, settings=None):
        return fingerprint(self.root, lesson if lesson is not None else {"id": 2},
                           route or self.route, deps if deps is not None else ["asset", "voice"],
                           settings if settings is not None else {"fps": 30})

    def test_stability(self):
        self.assertEqual(self.digest(deps=["voice", "asset", "voice"]),
                         self.digest())
        self.assertEqual(self.digest(lesson={"a": 1, "b": 2}),
                         self.digest(lesson={"b": 2, "a": 1}))

    def test_content_changes(self):
        for name in ("render.py", "compose.py", "asset", "voice"):
            with self.subTest(name=name):
                before = self.digest()
                (self.root / name).write_text("changed")
                self.assertNotEqual(before, self.digest())

    def test_lesson_and_settings(self):
        self.assertNotEqual(self.digest(), self.digest(lesson={"id": 3}))
        self.assertNotEqual(self.digest(), self.digest(settings={"fps": 60}))

    def test_route_assignment(self):
        self.assertNotEqual(self.digest(), self.digest(route={
            "renderer": "compose.py", "composer": "render.py"}))

    def test_missing_dependency(self):
        with self.assertRaises(ValueError):
            self.digest(deps=["missing"])

    def test_unsafe_paths(self):
        for name in ("../outside", str(self.root / "asset")):
            with self.subTest(name=name), self.assertRaises(ValueError):
                self.digest(deps=[name])

    def test_nonfinite_settings(self):
        with self.assertRaises(ValueError):
            self.digest(settings={"fps": float("nan")})


if __name__ == "__main__":
    unittest.main()
