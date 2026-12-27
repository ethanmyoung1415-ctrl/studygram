"""Offline compositor integration regression. Run: python production/test_compose_smoke.py.
Synthetic frames are test fixtures, never publishable anatomy.
"""
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
import wave

from PIL import Image

SOURCE = Path(__file__).resolve().parent

@unittest.skipUnless(shutil.which("ffmpeg") and shutil.which("ffprobe"), "FFmpeg required")
class CompositorSmoke(unittest.TestCase):
    def test_valid_and_rejected_replacement(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            p = root / "production-output" / "2"
            seg = p / "segment0"
            seg.mkdir(parents=True)
            for name in ("compose_neuro.py", "upgrade-queue.json"):
                shutil.copyfile(SOURCE / name, root / name)
            timing = {"title": "Neuron anatomy", "frames": 24,
                      "segments": [{"start": 0, "end": 1, "text": "Dendrites receive input."}]}
            (p / "timing.json").write_text(json.dumps(timing))
            with wave.open(str(p / "voice.wav"), "wb") as voice:
                voice.setparams((1, 2, 24000, 0, "NONE", "not compressed"))
                voice.writeframes(bytes(48000))
            (seg / "range.json").write_text(json.dumps({"start": 0, "end": 24}))
            anchors = [{"Dendrites": [0.4 + i / 240, 0.4]} for i in range(24)]
            (seg / "anchors.json").write_text(json.dumps(anchors))
            for i in range(24):
                Image.new("RGB", (720, 1280), (30, 50, 70)).save(seg / f"{i:05d}.png")
            def render():
                return subprocess.run([sys.executable, str(root / "compose_neuro.py")],
                                      cwd=root, env={**os.environ, "LESSON": "2"},
                                      capture_output=True, text=True, timeout=120)
            result = render()
            self.assertEqual(result.returncode, 0, result.stderr)
            master = p / "master.mp4"
            original = master.read_bytes()
            quality = json.loads((p / "quality.json").read_text())
            self.assertEqual(quality["frames"], 24)
            self.assertEqual(quality["labels"]["Dendrites"], 24)
            self.assertTrue(quality["decode_pass"])
            self.assertEqual(quality["visual_review"], "pending")
            self.assertEqual(quality["sampled_frames"], [0, 12, 23])
            self.assertEqual(quality["contact_sheet"], "contact.png")
            with Image.open(p / "contact.png") as sheet:
                self.assertEqual(sheet.size, (540, 344))
                sheet.verify()
            original_sheet = (p / "contact.png").read_bytes()
            (p / "timing.json").write_text("{invalid json")
            result = render()
            self.assertNotEqual(result.returncode, 0)
            self.assertFalse((p / "quality.json").exists())
            self.assertEqual(master.read_bytes(), original)
            self.assertEqual((p / "contact.png").read_bytes(), original_sheet)
            (p / "timing.json").write_text(json.dumps(timing))
            result = render()
            self.assertEqual(result.returncode, 0, result.stderr)
            original = master.read_bytes()
            original_sheet = (p / "contact.png").read_bytes()
            for frame in anchors:
                frame["Dendrites"] = [0.4, 0.99]
            (seg / "anchors.json").write_text(json.dumps(anchors))
            result = render()
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("Anatomical anchors never visible", result.stderr)
            self.assertEqual(master.read_bytes(), original)
            self.assertFalse((p / "quality.json").exists())
            self.assertEqual((p / "contact.png").read_bytes(), original_sheet)

if __name__ == "__main__":
    unittest.main()
