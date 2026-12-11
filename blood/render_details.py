"""Render supplemental Blood reels and generate their quiz data."""

from concurrent.futures import ThreadPoolExecutor
import json
import os
from pathlib import Path
import sys

from kokoro_onnx import Kokoro

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "cinematic"))
from diagrams import render

lessons = json.loads((ROOT / "details.json").read_text())
reels = [
    dict(id=str(201 + index), chapter=121, title=title, video=f"blood/{slug}-details.mp4",
         body=[speech for _, speech, _ in scenes],
         questions=[dict(q=q, a=answer, wrong=wrong) for q, answer, *wrong in quiz])
    for index, (slug, title, scenes, quiz) in enumerate(lessons)
]
(ROOT / "details.js").write_text("window.bloodReels.push(..." + json.dumps(reels, ensure_ascii=False, indent=2) + ");\n")
models = Path(os.environ["STUDYGRAM_KOKORO_MODELS"])
voice = Kokoro(str(models / "kokoro-v1.0.onnx"), str(models / "voices-v1.0.bin"))
with ThreadPoolExecutor(max_workers=3) as pool:
    selected = [lesson for lesson in lessons if not sys.argv[1:] or lesson[0] in sys.argv[1:]]
    list(pool.map(lambda lesson: render(lesson, voice, "details"), selected))
