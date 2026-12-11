"""Render continuous anatomy motion locally and produce upload-ready StudyGram MP4s."""

import json
import math
import os
from pathlib import Path
import subprocess
import sys
import tempfile

from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"cinematic"))
from diagrams import punnett
from compose import narrate

from renderer import ORIGIN, Scene
from shots import render_shot, TYPING_LABELS, TYPING_PATTERNS

ROOT=Path(__file__).resolve().parents[1]
FONT="/usr/share/fonts/truetype/dejavu/DejaVuSans"
INK="#0b1524"
WHITE="#f0f6ff"
MINT="#95eadf"
SIZE=(720,1280)
FPS=24


def font(size,bold=False):
    return ImageFont.truetype(FONT+("-Bold" if bold else "")+".ttf",size)


TITLE, SMALL, LABEL, CAP = font(44,True),font(21),font(23,True),font(29)


def wrap(draw,text,face,width):
    lines=[]
    line=""
    for word in text.split():
        trial=f"{line} {word}".strip()
        if line and draw.textlength(trial,font=face)>width:
            lines.append(line)
            line=word
        else:
            line=trial
    return lines+[line]


def label(draw,text,target,left,y):
    x=34 if left else 686-int(draw.textlength(text,font=LABEL))-22
    width=int(draw.textlength(text,font=LABEL))+22
    a=(x+width if left else x,y+19)
    draw.line((a,target),fill=INK,width=7)
    draw.line((a,target),fill=MINT,width=3)
    angle=math.atan2(target[1]-a[1],target[0]-a[0])
    draw.polygon([target,*[(target[0]-14*math.cos(angle+s),target[1]-14*math.sin(angle+s))
                           for s in (-.54,.54)]],fill=MINT)
    draw.rounded_rectangle((x,y,x+width,y+39),radius=9,fill="#14263a")
    draw.text((x+11,y+5),text,font=LABEL,fill=MINT)


def frame(scene,slug,title,heading,caption,step,t,fraction):
    canvas=Image.new("RGB",SIZE,INK)
    draw=ImageDraw.Draw(canvas)
    for i,line in enumerate(wrap(draw,title,TITLE,640)):
        draw.text((40,99+48*i), line,font=TITLE,fill=WHITE)
    draw.text((42,58),"STUDYGRAM / BLOOD",font=SMALL,fill=MINT)
    draw.text((42,215),heading,font=LABEL,fill="#edaaa7")
    inherited=(slug in ("hemophilia","sickle-cell") and step==2) or (slug=="abo-and-rh" and step==1)
    if inherited:
        punnett(draw,slug,t)
    else:
        render_shot(scene,slug,step,t)
        canvas.paste(scene.image(),ORIGIN)
        if slug=="blood-typing":
            for i,(name,clumps) in enumerate(zip(TYPING_LABELS,TYPING_PATTERNS[step])):
                x,y=scene.screen(scene.anchors[name])
                draw.text((x,y-103),name,font=LABEL,fill=WHITE,anchor="mm")
                if t>=1.75+i*.30:
                    draw.text((x,y+101),"Clumps" if clumps else "Smooth",font=LABEL,fill=MINT,anchor="mm")
                    draw.text((x,y+137),"Present" if clumps else "Absent",font=SMALL,fill=WHITE,anchor="mm")
            if step and t>=3.2:
                result=("","A positive","B negative","O negative")[step]
                draw.rounded_rectangle((152,742,568,826),20,fill="#25554e")
                draw.text((360,781),result,font=TITLE,fill=MINT,anchor="mm")
            elif not step:
                draw.text((360,778),"Clumping means the antigen is present",font=LABEL,fill=MINT,anchor="mm")
        else:
            anchors=sorted(scene.anchors.items(),key=lambda item:scene.screen(item[1])[1])
            for i,(name,anchor) in enumerate(anchors):
                target=scene.screen(anchor)
                y=max(282,min(782,int(target[1]-80)))
                if len(scene.anchors)>=3:
                    y=max(270,min(790,int(target[1]-48))) if slug=="hematocrit" else 282+i*63
                label(draw,name,target,i%2==0,y)
    if slug=="hematocrit" and step==2:
        draw.text((360,852),"18 ÷ 40 × 100 = 45%",font=TITLE,fill=MINT,anchor="mm",
                  stroke_width=3,stroke_fill=INK)
    draw.rounded_rectangle((31,922,689,1093),radius=21,fill="#182b40")
    for i,line in enumerate(wrap(draw,caption,CAP,602)):
        draw.text((54,945+37*i),line,font=CAP,fill=WHITE)
    draw.text((42,1110),"Teaching reconstruction · schematic",font=SMALL,fill="#a3b8cd")
    draw.rectangle((42,1163,678,1168),fill="#2c4058")
    draw.rectangle((42,1163,42+int(636*fraction),1168),fill=MINT)
    return canvas


def ffmpeg(*args):
    subprocess.run(["ffmpeg","-v","error","-y",*map(str,args)],check=True)


def render(scene,voice,lesson):
    slug,title,shots,_=lesson
    with tempfile.TemporaryDirectory() as temp:
        folder=Path(temp)
        segments=[]
        for step,(heading,speech,_) in enumerate(shots):
            sentences=[text.strip() for text in speech.split(". ") if text.strip()]
            for sentence in sentences:
                audio=folder/f"{len(segments)}.wav"
                narrate(sentence,audio,voice)
                duration=float(subprocess.check_output(
                    ["ffprobe","-v","error","-show_entries","format=duration",
                     "-of","default=nw=1:nk=1",str(audio)]))
                segments.append((step,heading,sentence,audio,math.ceil((duration+.22)*FPS)))
        total=sum(segment[-1] for segment in segments)
        prior_step=-1
        completed=elapsed=0
        clips=[]
        for i,(step,heading,sentence,audio,num_frames) in enumerate(segments):
            if step!=prior_step:
                elapsed=0
                prior_step=step
            clip=folder/f"{i}.mp4"
            clips.append(clip)
            command=["ffmpeg","-v","error","-y","-f","rawvideo","-pixel_format","rgb24",
                     "-video_size","720x1280","-framerate",str(FPS),"-i","pipe:0","-i",str(audio),
                     "-af","apad","-t",str(num_frames/FPS),"-c:v","libx264","-threads","2",
                     "-preset","veryfast","-crf","25","-pix_fmt","yuv420p","-c:a","aac",
                     "-b:a","48k","-ar","48000",str(clip)]
            with subprocess.Popen(command,stdin=subprocess.PIPE) as encoder:
                for tick in range(num_frames):
                    picture=frame(scene,slug,title,heading,sentence,step,(elapsed+tick)/FPS,
                                  (completed+tick+1)/total)
                    encoder.stdin.write(picture.tobytes())
                encoder.stdin.close()
                if encoder.wait():
                    raise RuntimeError("Encoding failed: "+slug)
            elapsed+=num_frames
            completed+=num_frames
        manifest=folder/"clips.txt"
        manifest.write_text("".join(f"file '{clip}'\n" for clip in clips))
        out=ROOT/f"{slug}-motion.mp4"
        ffmpeg("-f","concat","-safe","0","-i",manifest,"-c","copy","-movflags","+faststart",out)
        ffmpeg("-xerror","-i",out,"-f","null","-")
        print(f"{slug}: {total/FPS:.1f}s",flush=True)


if __name__=="__main__":
    lesson_file=json.loads((ROOT/"lessons.json").read_text())
    lesson_file.insert(0,["hematocrit","Blood layers and hematocrit",[
        ["Centrifuged blood","A centrifuge separates whole blood by density. The densest cells pack at the bottom.",[]],
        ["Three layers","Plasma sits at the top. The thin buffy coat holds white cells and platelets. Packed red cells form the bottom layer.",[]],
        ["Measure hematocrit","Divide packed red cell height by the total sample height. Eighteen millimeters out of forty is forty five percent.",[]]
    ],[]])
    voice=None
    if os.environ.get("STUDYGRAM_KOKORO_MODELS"):
        from kokoro_onnx import Kokoro
        models=Path(os.environ["STUDYGRAM_KOKORO_MODELS"])
        voice=Kokoro(str(models/"kokoro-v1.0.onnx"),str(models/"voices-v1.0.bin"))
    scene=Scene()
    for lesson in lesson_file:
        if not sys.argv[1:] or lesson[0] in sys.argv[1:]:
            render(scene,voice,lesson)
