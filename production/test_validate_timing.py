"""Regression cases for the frame-boundary contract; no media dependencies."""
import unittest
from production.validate_timing import validate

class TimingTests(unittest.TestCase):
    def test_valid(self):
        self.assertEqual(validate({"frames":48,"segments":[{"start":0,"end":1},{"start":1,"end":2}]}),48)
    def test_rounding(self):
        self.assertEqual(validate({"frames":48,"segments":[{"start":0,"end":1.01},{"start":1.01,"end":2.01}]}),48)
    def test_invalid(self):
        for frames, pairs in [(48,[]),(0,[(0,2)]),(True,[(0,2)]),(48,[(0,1),(1.1,2)]),(48,[(0,1),(0.9,2)]),(48,[(0,0.001),(0.001,2)]),(48,[(0,3)]),(48,[(0,float("nan"))]),(48,[(-1,2)])]:
            with self.subTest(frames=frames,pairs=pairs):
                with self.assertRaises(ValueError):
                    validate({"frames":frames,"segments":[{"start":a,"end":b} for a,b in pairs]})

if __name__ == "__main__":
    unittest.main()
