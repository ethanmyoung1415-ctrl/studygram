import re
"""Compose Blender shots, timed narration, and projected callouts for two Blood reels."""
import json
import math
import os
from pathlib import Path
import subprocess
import sys
import tempfile

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
W, H, FPS = 720, 1280, 24
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans"
MINT = "#a8f4dc"
WHITE = "#f3f7fb"
INK = "#101923"
LESSONS = {
    "hematocrit": ("Blood layers and hematocrit", [
        ("whole", "Whole blood", "A centrifuge separates blood into layers by density."),
        ("layers", "Plasma", "Plasma sits at the top of the tube."),
        ("layers", "Buffy coat", "White blood cells and platelets form the thin buffy coat."),
        ("layers", "Packed red cells", "Packed red blood cells are at the bottom."),
        ("layers", "Hematocrit", "To find hematocrit, divide the red cell height by the total sample height."),
        ("layers", "45%", "Eighteen millimeters out of forty gives a hematocrit of forty-five percent."),
    ]),
    "red-cells": ("Red cells and oxygen", [
        ("shape", "Thin center", "A red blood cell is a flexible disc with a thin center."),
        ("shape", "Thicker rim", "Its biconcave shape provides a large surface area relative to its volume."),
        ("oxygen", "Oxygen carried by hemoglobin", "In the lungs, oxygen binds to hemoglobin inside red blood cells."),
        ("oxygen", "Oxygen carried by hemoglobin", "Each hemoglobin molecule can carry up to four oxygen molecules."),
        ("delivery", "Oxygen toward nearby cells", "The heart pumps oxygen-rich blood to the tissues."),
        ("delivery", "Oxygen toward nearby cells", "In tissue capillaries, oxygen leaves hemoglobin and diffuses into nearby cells."),
    ]),
}


def run(*args):
    subprocess.run(["ffmpeg", "-v", "error", "-y", *map(str, args)], check=True)


def typeface(size, bold=False):
    return ImageFont.truetype(FONT + ("-Bold" if bold else "") + ".ttf", size)


TITLE, SMALL, CAP, LABEL = typeface(44, True), typeface(23), typeface(29), typeface(23, True)


def write_wrapped(draw, text, x, y, face, fill, max_width, spacing):
    line = ""
    for word in text.split():
        trial = f"{line} {word}".strip()
        if line and draw.textlength(trial, font=face) > max_width:
            draw.text((x,y), line, font=face, fill=fill)
            y += spacing
            line = word
        else:
            line = trial
    draw.text((x,y), line, font=face, fill=fill)


def arrow(draw, first, target):
    draw.line([first, target], fill=INK, width=8)
    draw.line([first, target], fill=MINT, width=3)
    theta = math.atan2(target[1]-first[1], target[0]-first[0])
    draw.polygon([target, *[(target[0]-16*math.cos(theta+s),target[1]-16*math.sin(theta+s))
                            for s in (-.48,.48)]], fill=MINT)


def scientific_pronunciation(text):
    # These substitutions apply only to speech. Captions retain scientific spelling.
    spoken = re.sub(r"\bRh D\b", "R H dee", text)
    spoken = re.sub(r"\bRh\b", "R H", spoken)
    sounds = {"A": "ay", "B": "bee", "D": "dee", "O": "oh"}
    spoken = re.sub(r"\b([Aa]nti)[- ]([ABD])\b",
                    lambda match: match[1] + " " + sounds[match[2]], spoken)
    spoken = re.sub(r"\bA[ -]?B\b", "ay bee", spoken)
    spoken = re.sub(r"\b([AB]) O\b", lambda match: sounds[match[1]] + " oh", spoken)
    spoken = re.sub(r"\b([ABDO])(?= antigen| allele| positive| negative| red cells| and [BD]\b| or [BO]\b|, [BD]\b)",
                    lambda match: sounds[match[1]], spoken)
    spoken = re.sub(r"\b([Tt]ype) ([ABDO])\b", lambda match: match[1] + " " + sounds[match[2]], spoken)
    return re.sub(r"\b([BDO])\b", lambda match: sounds[match[1]], spoken)


def narrate(text, path, voice):
    text = scientific_pronunciation(text)
    if voice:
        import wave
        samples, rate = voice.create(text, voice="af_heart", speed=.96, lang="en-us")
        pcm = (samples.clip(-1, 1) * 32767).astype("<i2")
        with wave.open(str(path), "wb") as output:
            output.setparams((1, 2, rate, 0, "NONE", "not compressed"))
            output.writeframes(pcm.tobytes())
    else:
        words = path.with_suffix(".txt")
        words.write_text(text)
        run("-f", "lavfi", "-i", f"flite=textfile={words}:voice=slt", path)


def draw_frame(background, anchors, title, label, text, elapsed, progress):
    frame = Image.new("RGB", (W,H), INK)
    grow = 1 + .045 * (1 - math.exp(-elapsed / 2.7))
    width, height = round(590 * grow), round(760 * grow)
    ox, oy = (W-width)//2, 194 - (height-760)//2
    image = background.resize((width,height), Image.Resampling.BILINEAR)
    frame.paste(image,(ox,oy))
    draw = ImageDraw.Draw(frame)
    draw.text((40,66), "STUDYGRAM / BLOOD", font=SMALL, fill=MINT)
    write_wrapped(draw,title,40,105,TITLE,WHITE,640,49)
    if label in anchors:
        ax, ay = anchors[label]
        target = (ox+ax*width, oy+ay*height)
        box_width = int(draw.textlength(label,font=LABEL))+26
        lx = 30 if target[0] > W/2 else W-box_width-30
        ly = int(min(785,max(237,target[1]-80)))
        arrow(draw, (lx+box_width if target[0]>W/2 else lx,ly+20),target)
        draw.rounded_rectangle((lx,ly,lx+box_width,ly+43),9,fill="#192937")
        draw.text((lx+13,ly+7),label,font=LABEL,fill=MINT)
    else:
        points = {key:(ox+x*width,oy+y*height) for key,(x,y) in anchors.items()}
        top, boundary, bottom = (points[key][1] for key in ("Top","Boundary","Bottom"))
        for x, y, end, name in [(230,top,bottom,"40 mm total"),(480,boundary,bottom,"18 mm red cells")]:
            draw.line((x,y,x,end), fill=MINT, width=4)
            for mark in (y,end):
                draw.line((x-10,mark,x+10,mark),fill=MINT,width=4)
            draw.text((x,(y+end)/2),name,font=LABEL,fill=WHITE,anchor="ms",stroke_width=2,stroke_fill=INK)
        draw.text((W//2,856),"18 ÷ 40 × 100 = 45%",font=TITLE,anchor="mm",fill=MINT,
                  stroke_width=3,stroke_fill=INK)
    draw.rounded_rectangle((27,943,W-27,1114),radius=20,fill="#233647")
    write_wrapped(draw,text,49,966,CAP,WHITE,W-100,38)
    draw.text((42,1128), "3D teaching model · schematic", font=SMALL, fill="#a7bac9")
    draw.rectangle((43,1173,W-43,1179),fill="#314457")
    draw.rectangle((43,1173,43+int((W-86)*progress),1179),fill=MINT)
    return frame


def compose(source, slug, voice):
    title, segments = LESSONS[slug]
    with tempfile.TemporaryDirectory() as directory:
        folder = Path(directory)
        prepared = []
        for index, (name, label, text) in enumerate(segments):
            audio = folder / f"{index}.wav"
            narrate(text, audio, voice)
            sec = float(subprocess.check_output(["ffprobe","-v","error","-show_entries",
                        "format=duration","-of","default=nw=1:nk=1",str(audio)]))
            frames = math.ceil((sec + .35) * FPS)
            prepared.append((name,label,text,audio,frames))
        total_frames = sum(segment[-1] for segment in prepared)
        completed, clips = 0, []
        for index, (name, label, text, audio, frames) in enumerate(prepared):
            background = Image.open(source / f"{name}.png").convert("RGB")
            anchors = json.loads((source / f"{name}.json").read_text())
            target = folder / f"{index}.mp4"
            clips.append(target)
            command = ["ffmpeg","-v","error","-y","-f","rawvideo","-pixel_format","rgb24",
                       "-video_size",f"{W}x{H}","-framerate",str(FPS),"-i","pipe:0","-i",str(audio),
                       "-af","apad","-t",str(frames/FPS),"-c:v","libx264","-threads","3",
                       "-preset","fast","-crf","26","-pix_fmt","yuv420p",
                       "-c:a","aac","-b:a","48k","-ar","48000",str(target)]
            with subprocess.Popen(command,stdin=subprocess.PIPE) as encoder:
                for frame in range(frames):
                    im = draw_frame(background, anchors, title, label, text, frame/FPS,
                                    (completed+frame+1)/total_frames)
                    encoder.stdin.write(im.tobytes())
                encoder.stdin.close()
                if encoder.wait():
                    raise RuntimeError(f"Encoding failed for {slug}: {label}")
            completed += frames
        manifest = folder / "concat.txt"
        manifest.write_text("".join(f"file '{clip}'\n" for clip in clips))
        target = ROOT / f"{slug}-cinematic.mp4"
        run("-f","concat","-safe","0","-i",manifest,"-c","copy","-movflags","+faststart",target)
        run("-xerror","-i",target,"-f","null","-")
        print(target.name, flush=True)


def main():
    voice_dir = os.environ.get("STUDYGRAM_KOKORO_MODELS")
    voice = None
    if voice_dir:
        from kokoro_onnx import Kokoro
        folder = Path(voice_dir)
        voice = Kokoro(str(folder/"kokoro-v1.0.onnx"), str(folder/"voices-v1.0.bin"))
    else:
        print("Composing with the installed Flite fallback voice.", flush=True)
    for slug in LESSONS:
        compose(Path(sys.argv[1]), slug, voice)


if __name__ == "__main__":
    main()
