"""Compose timed teaching diagrams for lessons whose main content is a process or comparison."""
from concurrent.futures import ThreadPoolExecutor
import json
import math
import os
from pathlib import Path
import subprocess
import tempfile
import threading

from PIL import Image, ImageDraw

from compose import CAP, FPS, H, INK, MINT, ROOT, SMALL, TITLE, W, WHITE, arrow, narrate, run, typeface, write_wrapped

from worked_examples import draw_example

LABEL = typeface(26, True)
LINE = "#6689a3"
PANEL = "#1c2d3c"
PINK = "#f3a2a0"
VOICE_LOCK = threading.Lock()


def vertical_flow(draw, labels, visible):
    origin = 332 if len(labels) == 3 else 396
    for i, label in enumerate(labels[:visible]):
        y = origin + i * 136
        if i:
            arrow(draw, (360, y - 61), (360, y - 13))
        draw.rounded_rectangle((69, y, 651, y + 76), 18, fill=PANEL, outline=LINE, width=2)
        draw.ellipse((95,y+31,109,y+45),fill=MINT)
        size = 26
        face = LABEL
        while draw.textlength(label, font=face) > 505:
            size -= 1
            face = typeface(size, True)
        draw.text((126, y + 38), label, font=face, fill=WHITE, anchor="lm")


def typing_wells(draw, labels, visible, step, tick):
    if step == 1:
        vertical_flow(draw, labels, visible)
        return
    for i, label in enumerate(labels[:visible]):
        x = 140 + 220 * i
        draw.ellipse((x-73,412,x+73,558), fill="#351e2a", outline="#f5a0a1", width=4)
        draw.ellipse((x-63,422,x+63,548), outline="#864559", width=2)
        spread = max(.24, 1 - (tick % 1.8) / 1.8 * .76) if label.endswith("clumps") else 1
        for p in range(15):
            angle = p * 2.3999
            radius = 46 * math.sqrt(p / 15) * spread
            px, py = x+math.cos(angle)*radius, 485+math.sin(angle)*radius
            draw.ellipse((px-4,py-4,px+4,py+4),fill=PINK)
        draw.text((x,598),label,font=typeface(20,True),fill=MINT,anchor="mm")


def punnett(draw, slug, tick):
    if slug == "sickle-cell":
        columns, rows, cells = ("A","S"), ("A","S"), ("AA","AS","AS","SS")
    elif slug == "abo-and-rh":
        columns, rows, cells = ("A","O"), ("B","O"), ("AB","BO","AO","OO")
    else:
        columns, rows, cells = ("Xᴺ","Xʰ"), ("Xᴺ","Y"), ("XᴺXᴺ","XᴺXʰ","XᴺY","XʰY")
    for i, value in enumerate(columns):
        draw.text((274 + i*164,350),value,font=LABEL,fill=MINT,anchor="mm")
    for i, value in enumerate(rows):
        draw.text((170,428+i*114),value,font=LABEL,fill=MINT,anchor="rm")
    for i, value in enumerate(cells):
        x,y=199+i%2*164,380+i//2*114
        shown=tick>(i*.30)
        color="#744354" if i==3 and shown else PANEL
        draw.rounded_rectangle((x,y,x+150,y+97),14,fill=color,outline=LINE,width=2)
        if shown:
            draw.text((x+75,y+48),value,font=LABEL,fill=WHITE,anchor="mm")


def frame(slug, title, heading, caption, labels, step, tick, fraction):
    im = Image.new("RGB",(W,H),INK)
    draw = ImageDraw.Draw(im)
    draw.text((40,66),"STUDYGRAM / BLOOD",font=SMALL,fill=MINT)
    write_wrapped(draw,title,40,107,TITLE,WHITE,640,53)
    draw.line((42,249,678,249),fill=LINE,width=2)
    write_wrapped(draw,heading,44,270,LABEL,PINK,632,32)
    visible = min(len(labels), 1 + int(tick / 1.1))
    if draw_example(draw, slug, step, tick):
        pass
    elif slug == "blood-typing":
        typing_wells(draw,labels,visible,step,tick)
    elif (slug in ("hemophilia","sickle-cell") and step==2) or (slug=="abo-and-rh" and step==1):
        punnett(draw,slug,tick)
        draw.text((360,662),labels[-1],font=LABEL,fill=MINT,anchor="mm")
    else:
        vertical_flow(draw,labels,visible)
    draw.rounded_rectangle((27,943,W-27,1114),20,fill="#233647")
    write_wrapped(draw,caption,49,968,CAP,WHITE,W-100,38)
    draw.rectangle((43,1173,W-43,1179),fill="#314457")
    draw.rectangle((43,1173,43+int((W-86)*fraction),1179),fill=MINT)
    return im


def captions(speech):
    # Each spoken sentence gets its own caption and audio timing.
    return [sentence.strip() for sentence in speech.split(". ") if sentence.strip()]


def render(lesson, voice, suffix="cinematic"):
    slug,title,scenes,_ = lesson
    with tempfile.TemporaryDirectory() as directory:
        temp = Path(directory)
        clips, segments = [], []
        for step,(heading,speech,labels) in enumerate(scenes):
            for sentence in captions(speech):
                audio = temp / f"{len(segments)}.wav"
                with VOICE_LOCK:
                    narrate(sentence,audio,voice)
                seconds=float(subprocess.check_output(["ffprobe","-v","error","-show_entries",
                            "format=duration","-of","default=nw=1:nk=1",str(audio)]))
                segments.append((step,heading,sentence,labels,audio,math.ceil((seconds+.25)*FPS)))
        total=sum(segment[-1] for segment in segments)
        completed, elapsed, previous = 0, 0, -1
        for index,(step,heading,sentence,labels,audio,num_frames) in enumerate(segments):
            if step != previous:
                elapsed=0
                previous=step
            output=temp/f"{index}.mp4"
            clips.append(output)
            command=["ffmpeg","-v","error","-y","-f","rawvideo","-pixel_format","rgb24",
                     "-video_size",f"{W}x{H}","-framerate","12","-i","pipe:0","-i",str(audio),
                     "-af","apad","-t",str(num_frames/FPS),"-r",str(FPS),"-c:v","libx264",
                     "-threads","2","-preset","veryfast","-crf","28","-pix_fmt","yuv420p",
                     "-c:a","aac","-b:a","40k","-ar","48000",str(output)]
            with subprocess.Popen(command,stdin=subprocess.PIPE) as encoder:
                for tick in range(0,num_frames,2):
                    picture=frame(slug,title,heading,sentence,labels,step,(elapsed+tick)/FPS,
                                  (completed+tick+1)/total)
                    encoder.stdin.write(picture.tobytes())
                encoder.stdin.close()
                if encoder.wait():
                    raise RuntimeError(f"Encoding failed for {slug}")
            completed+=num_frames
            elapsed+=num_frames
        manifest=temp/"concat.txt"
        manifest.write_text("".join(f"file '{clip}'\n" for clip in clips))
        target=ROOT/f"{slug}-{suffix}.mp4"
        run("-f","concat","-safe","0","-i",manifest,"-c","copy","-movflags","+faststart",target)
        run("-xerror","-i",target,"-f","null","-")
        print(target.name,flush=True)


if __name__=="__main__":
    from kokoro_onnx import Kokoro
    models=Path(os.environ["STUDYGRAM_KOKORO_MODELS"])
    voice=Kokoro(str(models/"kokoro-v1.0.onnx"),str(models/"voices-v1.0.bin"))
    lessons=json.loads((ROOT/"lessons.json").read_text())[1:]
    with ThreadPoolExecutor(max_workers=3) as pool:
        list(pool.map(lambda lesson: render(lesson,voice),lessons))
