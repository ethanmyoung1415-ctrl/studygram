"""Render the Blood lesson manifest into narrated MP4s and the website quiz bank."""
from concurrent.futures import ThreadPoolExecutor
import json
import math
from pathlib import Path
import subprocess
import tempfile

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent
WIDTH, HEIGHT = 540, 960
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans"
MINT = "#a8f4dc"
WHITE = "#f3f7fb"


def font(size, bold=False):
    return ImageFont.truetype(FONT + ("-Bold" if bold else "") + ".ttf", size)


def wrapped(draw, text, x, y, face, color, width, leading):
    line = ""
    for word in text.split():
        candidate = f"{line} {word}".strip()
        if line and draw.textlength(candidate, font=face) > width:
            draw.text((x, y), line, font=face, fill=color)
            y += leading
            line = word
        else:
            line = candidate
    draw.text((x, y), line, font=face, fill=color)


def diagram(draw, slug, step, labels, visible):
    if slug == "blood-typing":
        for i, label in enumerate(labels[:visible]):
            x = 105 + i * 165 if len(labels) == 3 else 155 + i * 230
            draw.ellipse((x - 49, 343, x + 49, 441), fill="#602936", outline="#f3a2a0", width=4)
            if slug == "blood-typing" and (label.endswith(": clumps") or label.startswith("Clumps")):
                for dx, dy in ((-15, -14), (7, -18), (13, 12), (-6, 15), (0, 1)):
                    draw.ellipse((x + dx - 7, 392 + dy - 7, x + dx + 7, 392 + dy + 7), fill="#f38d92")
            draw.text((x, 468), label.split(" = ")[0], font=font(16, True), anchor="mm", fill=WHITE)
        return
    if slug in {"red-cells", "sickle-cell", "beta-thalassemia"} and step < 2:
        draw.ellipse((186, 276, 354, 350), fill="#bd4055", outline="#f38d92", width=4)
        draw.ellipse((226, 295, 314, 326), fill="#782838")
        if slug == "sickle-cell":
            draw.arc((236, 270, 324, 353), start=10, end=170, fill="#f9c7a7", width=7)
        offset = 370
    else:
        offset = 300
    for i, label in enumerate(labels[:visible]):
        y = offset + i * 78
        draw.rounded_rectangle((54, y, 486, y + 59), 15, fill="#223747", outline="#4c7284", width=2)
        draw.text((270, y + 30), label, font=font(21, True), anchor="mm", fill=MINT)
        if i + 1 < visible:
            draw.line((270, y + 59, 270, y + 71), fill=MINT, width=3)
            draw.polygon([(265, y + 69), (275, y + 69), (270, y + 76)], fill=MINT)


def make_frame(path, lesson, step, visible):
    slug, title, scenes, _ = lesson
    heading, speech, labels = scenes[step]
    im = Image.new("RGB", (WIDTH, HEIGHT), "#101923")
    draw = ImageDraw.Draw(im)
    draw.text((42, 93), "STUDYGRAM / BLOOD", font=font(20, True), fill=MINT)
    wrapped(draw, title, 42, 132, font(33, True), WHITE, 456, 40)
    wrapped(draw, heading, 42, 225, font(23, True), "#f3a2a0", 456, 28)
    diagram(draw, slug, step, labels, visible)
    draw.rounded_rectangle((32, 628, 508, 814), 19, fill="#243649")
    wrapped(draw, speech, 53, 648, font(20), WHITE, 433, 28)
    im.save(path)


def run(*args):
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", *args], check=True)


def render(lesson):
    slug, _, scenes, _ = lesson
    with tempfile.TemporaryDirectory() as directory:
        temp = Path(directory)
        clips = []
        for step, (_, speech, labels) in enumerate(scenes):
            voice_text = temp / "voice.txt"
            voice_text.write_text(speech.replace("–", "-").replace("’", "'"))
            voice = temp / "voice.wav"
            run("-f", "lavfi", "-i", f"flite=textfile={voice_text}:voice=slt", str(voice))
            duration = float(subprocess.check_output([
                "ffprobe", "-v", "error", "-show_entries", "format=duration",
                "-of", "default=nw=1:nk=1", str(voice),
            ]))
            duration = math.ceil((duration + 0.5) * 4) / 4
            frames = temp / "frames.txt"
            pictures = []
            for visible in range(1, len(labels) + 1):
                picture = temp / f"frame-{visible}.png"
                make_frame(picture, lesson, step, visible)
                pictures.append(picture)
            reveal = max(1, math.floor(duration / len(labels) * 2) / 2)
            frames.write_text("".join(
                f"file '{picture}'\nduration {reveal if i < len(pictures) - 1 else duration - reveal * i}\n"
                for i, picture in enumerate(pictures)
            ) + f"file '{pictures[-1]}'\n")
            clip = temp / f"scene-{step}.mp4"
            run("-f", "concat", "-safe", "0", "-i", str(frames), "-i", str(voice),
                "-af", "apad", "-t", str(duration), "-r", "24", "-c:v", "libx264",
                "-threads", "2", "-preset", "veryfast", "-crf", "27", "-pix_fmt", "yuv420p",
                "-c:a", "aac", "-b:a", "32k", "-ar", "44100", str(clip))
            clips.append(clip)
        concat = temp / "clips.txt"
        concat.write_text("".join(f"file '{clip}'\n" for clip in clips))
        run("-f", "concat", "-safe", "0", "-i", str(concat), "-c", "copy", "-movflags",
            "+faststart", str(ROOT / f"{slug}.mp4"))
    print(f"Rendered {slug}", flush=True)


def main():
    lessons = json.loads((ROOT / "lessons.json").read_text())
    reels = [
        dict(id=str(i), chapter=12, title=title, video=f"blood/{slug}.mp4",
             body=[speech for _, speech, _ in scenes],
             questions=[dict(q=q, a=answer, wrong=wrong) for q, answer, *wrong in quiz])
        for i, (slug, title, scenes, quiz) in enumerate(lessons, 102)
    ]
    (ROOT / "series.js").write_text(
        "window.bloodReels.push(..."
        + json.dumps(reels, ensure_ascii=False, indent=2)
        + ");\n"
    )
    with ThreadPoolExecutor(max_workers=4) as pool:
        list(pool.map(render, lessons))


if __name__ == "__main__":
    main()
