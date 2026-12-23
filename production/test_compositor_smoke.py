"""Offline compositor integration smoke test; no cloud jobs or production writes.
Run: python production/test_compositor_smoke.py
Synthetic frames test encoding and timing, not anatomical quality.
"""
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
import wave
from PIL import Image

SCRIPT = Path(__file__).resolve().with_name("compose_neuro.py")

class CompositorSmoke(unittest.TestCase):
    def test_valid_and_invalid_caption_ranges(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            p = root / "production-output" / "2"
            p.mkdir(parents=True)
            timing = {"title": "Synthetic test", "frames": 12,
                      "segments": [{"start": 0, "end": 0.25, "text": "First"},
                                   {"start": 0.25, "end": 0.5, "text": "Second"}]}
            (p / "timing.json").write_text(json.dumps(timing))
            with wave.open(str(p / "voice.wav"), "wb") as w:
                w.setparams((1, 2, 24000, 0, "NONE", "not compressed"))
                w.writeframes(bytes(24000))
            for i in range(2):
                folder = p / f"segment{i}"
                folder.mkdir()
                (folder / "range.json").write_text(json.dumps({"start": i*6, "end": (i+1)*6}))
                (folder / "anchors.json").write_text(json.dumps([{"Test": [0.5, 0.4]}]*6))
                for f in range(i*6, (i+1)*6):
                    Image.new("RGB", (720, 1280), (20+f, 50, 80)).save(folder / f"{f:05d}.png")
            def run():
                return subprocess.run([sys.executable, str(SCRIPT)], cwd=root,
                    env={**os.environ, "LESSON": "2"}, capture_output=True, text=True, timeout=120)
            result = run()
            self.assertEqual(result.returncode, 0, result.stderr)
            quality = json.loads((p / "quality.json").read_text())
            self.assertEqual(quality["frames"], 12)
            self.assertTrue(quality["decode_pass"])
            self.assertEqual(quality["labels"]["Test"], 12)
            self.assertEqual(quality["visual_review"], "pending")
            master = (p / "master.mp4").read_bytes()
            (p / "segment1" / "range.json").write_text(json.dumps({"start": 7, "end": 12}))
            result = run()
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("Caption/frame alignment mismatch", result.stderr)
            self.assertFalse((p / "quality.json").exists())
            self.assertEqual((p / "master.mp4").read_bytes(), master)

if __name__ == "__main__":
    unittest.main()
