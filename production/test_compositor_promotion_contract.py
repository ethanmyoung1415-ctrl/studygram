"""Static regression checks for compositor promotion ordering; no rendering required."""
import pathlib
import unittest

SOURCE = pathlib.Path(__file__).with_name("compose_neuro.py")

class PromotionContract(unittest.TestCase):
    def test_checks_precede_master_promotion(self):
        source = SOURCE.read_text()
        promotion = source.index("out.replace(p/'master.mp4')")
        for marker in ("if proc.wait():", "if encoded_frames != count:", "'-xerror'", "if never_visible:"):
            with self.subTest(marker=marker):
                self.assertLess(source.index(marker), promotion)

    def test_staging_and_pending_review(self):
        source = SOURCE.read_text()
        self.assertIn("out=p/'master.pending.mp4'", source)
        self.assertIn("'visual_review': 'pending'", source)
        self.assertLess(source.index("quality_path.unlink"), source.index("subprocess.Popen"))

if __name__ == "__main__":
    unittest.main()
