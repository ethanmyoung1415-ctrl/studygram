"""Render the Blood hematocrit reel. Requires Pillow and FFmpeg with flite."""
from pathlib import Path
import subprocess
import tempfile

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent
WIDTH, HEIGHT, FPS = 720, 1280, 24
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans"
BOLD = ImageFont.truetype(FONT + "-Bold.ttf", 52)
LABEL = ImageFont.truetype(FONT + "-Bold.ttf", 30)
SMALL = ImageFont.truetype(FONT + ".ttf", 27)
SCENES = [
    (6, "Spin a blood sample", "Centrifuging a blood sample separates it into layers.", "Whole blood separates by density."),
    (9, "Read the layers", "Plasma rises to the top. The thin buffy coat contains white blood cells and platelets. Red blood cells pack at the bottom.", "Plasma · Buffy coat · Red cells"),
    (9, "Find hematocrit", "Divide the packed red cell height by the total sample height and multiply by one hundred. Eighteen out of forty gives forty five percent.", "18 mm ÷ 40 mm × 100 = 45%"),
]


def frame(scene, time):
    _, title, _, caption = SCENES[scene]
    im = Image.new("RGB", (WIDTH, HEIGHT), "#101923")
    draw = ImageDraw.Draw(im)
    draw.text((64, 111), "STUDYGRAM / BLOOD", font=LABEL, fill="#a8f4dc")
    draw.text((60, 188), title, font=BOLD, fill="#ffffff")
    box = (154, 335, 348, 823)
    draw.rounded_rectangle((145, 324, 357, 835), radius=104, fill="#8ea4b6")
    sample = Image.new("RGB", (194, 488), "#a83248")
    layers = ImageDraw.Draw(sample)
    reveal = min(1, time / 1.8) if scene == 0 else 1
    boundary = round(268 * reveal)
    if boundary:
        layers.rectangle((0, 0, 194, boundary - 1), fill="#efbe61")
        layers.rectangle((0, boundary - 8, 194, boundary), fill="#f3edd8")
    mask = Image.new("L", sample.size)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, 193, 487), radius=96, fill=255)
    im.paste(sample, box[:2], mask)
    if scene:
        for y, label in [(442, "Plasma"), (600, "Buffy coat"), (704, "Red cells")]:
            draw.line((344, y, 393, y), width=3, fill="#a8f4dc")
            draw.text((407, y), label, anchor="lm", font=LABEL, fill="#ffffff")
    if scene == 2:
        draw.line((122, 604, 122, 823), width=5, fill="#a8f4dc")
        for y in (604, 823):
            draw.line((111, y, 133, y), width=5, fill="#a8f4dc")
    draw.rounded_rectangle((50, 874, 670, 989), radius=24, fill="#243649")
    draw.text((360, 932), caption, anchor="mm", font=SMALL, fill="#ffffff")
    return im


def render():
    with tempfile.TemporaryDirectory() as directory:
        folder = Path(directory)
        clips = []
        for index, (duration, _, narration, _) in enumerate(SCENES):
            voice = folder / f"{index}.txt"
            voice.write_text(narration)
            clip = folder / f"{index}.mp4"
            clips.append(clip)
            command = [
                "ffmpeg", "-loglevel", "error", "-y", "-f", "rawvideo", "-pixel_format", "rgb24",
                "-video_size", f"{WIDTH}x{HEIGHT}", "-framerate", str(FPS), "-i", "pipe:0",
                "-f", "lavfi", "-i", f"flite=textfile={voice}:voice=slt", "-af", "apad",
                "-t", str(duration), "-c:v", "libx264", "-preset", "fast", "-crf", "23",
                "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "48k", "-ar", "44100",
                str(clip),
            ]
            with subprocess.Popen(command, stdin=subprocess.PIPE) as encoder:
                for tick in range(duration * FPS):
                    encoder.stdin.write(frame(index, tick / FPS).tobytes())
                encoder.stdin.close()
                if encoder.wait():
                    raise RuntimeError(f"Encoding failed for scene {index + 1}")
        manifest = folder / "clips.txt"
        manifest.write_text("".join(f"file '{clip}'\n" for clip in clips))
        subprocess.run([
            "ffmpeg", "-loglevel", "error", "-y", "-f", "concat", "-safe", "0",
            "-i", str(manifest), "-c", "copy", "-movflags", "+faststart",
            str(ROOT / "hematocrit.mp4"),
        ], check=True)


if __name__ == "__main__":
    render()
