import json, subprocess, tempfile, textwrap, pathlib, os
from PIL import Image, ImageDraw, ImageFont
from kokoro import KPipeline
import soundfile as sf
import numpy as np
root=pathlib.Path(__file__).resolve().parent.parent
job=json.loads((root/'studio/pilot.json').read_text())
out=root/'studio-output'
out.mkdir(exist_ok=True)
pipeline=KPipeline(lang_code='a')
font='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
bold='/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
def run(*args): subprocess.run(args,check=True)
def wrap(draw, text, f, width):
    lines=[]; line=''
    for word in text.split():
        test=(line+' '+word).strip()
        if line and draw.textlength(test,font=f)>width: lines.append(line); line=word
        else: line=test
    return lines+[line]
import math
from PIL import ImageFilter
W,H=540,960
def animation_frame(scene,i,t,duration):
    p=min(1,t/max(duration,.01))
    im=Image.new('RGB',(W,H),'#0b1422'); d=ImageDraw.Draw(im)
    mint='#65e8c4'; gold='#f9cc80'; white='#e6eefb'; muted='#9cacc4'
    def font_at(n,b=False): return ImageFont.truetype(bold if b else font,n)
    def label(x,y,txt,n=17,color=white): d.text((x,y),txt,font=font_at(n,True),fill=color,anchor='mm')
    def line(points,color,width=3): d.line(points,fill=color,width=width,joint='curve')
    def dot(x,y,r,col): d.ellipse((x-r,y-r,x+r,y+r),fill=col)
    def pulse(points,phase,col=mint):
        lengths=[math.dist(a,b) for a,b in zip(points,points[1:])]
        dist=(phase%1)*sum(lengths)
        for j,l in enumerate(lengths):
            if dist<=l:
                a,b=points[j:j+2]; q=dist/max(l,.01); x=a[0]+(b[0]-a[0])*q; y=a[1]+(b[1]-a[1])*q
                d.ellipse((x-11,y-11,x+11,y+11),outline=col,width=2);dot(x,y,5,col);return
            dist-=l
    # Quiet editorial framing, no decorative text cards over the illustration.
    d.text((28,35),'STUDYGRAM   /   HEARING',font=font_at(14,True),fill=mint)
    y=76
    for txt in wrap(d,scene['heading'],font_at(36,True),484):
        d.text((28,y),txt,font=font_at(36,True),fill=white);y+=44
    d.rounded_rectangle((20,184,520,730),radius=24,fill='#132337',outline='#30465c',width=2)
    if i==0:
        # Lateral schematic of external canal and tympanic membrane.
        d.ellipse((38,270,160,579),fill='#ab7565',outline='#e7ae92',width=5)
        d.ellipse((62,302,134,548),fill='#513f47',outline='#cf927b',width=5)
        d.rounded_rectangle((100,385,270,466),radius=35,fill='#a87564',outline='#e9af91',width=3)
        d.rounded_rectangle((112,405,269,445),radius=19,fill='#172638')
        wobble=5*math.sin(t*14)
        line([(270+wobble,376),(283-wobble,477)],gold,8)
        # Three distinguishable articulated ossicles, mechanically oscillating.
        a=(282,421); b=(319+2*wobble,374); c=(350,400); e=(389+wobble,421)
        line([a,b,c],white,12);dot(*b,10,white);line([c,(353,430),e],gold,9)
        d.ellipse((382+wobble,411,404+wobble,434),outline=gold,width=5)
        d.rounded_rectangle((405,350,483,488),radius=34,fill='#38566d',outline='#7198b6',width=3)
        for k in range(4):
            x=38+((t*83+k*55)%220)
            line([(x+8*math.sin((yy-420)/33),yy) for yy in range(387,456,3)],mint,3)
        label(147,590,'Ear canal');line([(147,570),(147,450)],muted,1)
        label(265,630,'Eardrum');line([(265,610),(275,481)],muted,1)
        label(380,305,'Ossicles');line([(380,325),(340,371)],muted,1)
    elif i==1:
        # Fluid-filled cochlear spiral; pulse travels inward along the duct.
        d.ellipse((184,253,489,599),fill='#28495f',outline='#6e9fb3',width=5)
        spiral=[]
        for j in range(330):
            q=j/329; angle=math.pi+q*math.pi*4.3; rad=139*(1-q)+13
            spiral.append((337+rad*math.cos(angle),425+rad*math.sin(angle)))
        line(spiral,'#0a1728',34);line(spiral,'#4b8296',23);line(spiral,'#85d7d4',2)
        x=123+5*math.sin(t*12)
        line([(61,379),(95,415),(x,415)],gold,11)
        d.ellipse((x-5,403,x+20,427),outline=gold,width=5)
        d.ellipse((154,394,176,450),fill='#e2a879',outline=white,width=2)
        line([(176,425),spiral[0]],mint,7)
        for k in range(4): pulse(spiral,t*.40+k*.21)
        label(103,320,'Stapes');line([(103,340),(102,398)],muted,1)
        label(114,500,'Oval window');line([(114,480),(163,450)],muted,1)
        label(337,649,'Cochlea');line([(337,627),(337,590)],muted,1)
    else:
        # Enlarged cross-section of sensory hair cells and afferent nerve fibers.
        pts=[(x,475+12*math.sin(x/48-t*7)) for x in range(45,494,3)]
        line(pts,'#7198b6',9)
        for k in range(6):
            x=82+k*72; y=461+12*math.sin(x/48-t*7)
            d.rounded_rectangle((x-19,y-81,x+19,y),radius=15,fill='#c9936f',outline='#ffd9a6',width=2)
            tilt=12*math.sin(t*7+x/48)
            for j in range(5):
                xx=x-15+j*7; line([(xx,y-81),(xx+tilt,y-115-j*4)],gold,4)
            path=[(x,y),(x,535),(270,590),(442,626)]
            line(path,'#59899d',4);pulse(path,t*.7+k*.15)
        d.ellipse((428,605,472,647),fill='#b5a1d5',outline=white,width=2)
        label(270,290,'Fluid motion',20,mint)
        for k in range(3):
            xx=75+((t*65+k*125)%370);line([(xx,325),(xx+28,325)],mint,3);line([(xx+20,317),(xx+28,325),(xx+20,333)],mint,3)
        label(270,391,'Hair cells',18);label(270,680,'Auditory nerve → brain',17,mint)
    d.text((28,755),'MECHANISM',font=font_at(13,True),fill=muted)
    y=783
    for txt in wrap(d,scene['caption'],font_at(27,True),484):
        d.text((28,y),txt,font=font_at(27,True),fill=white);y+=34
    d.rounded_rectangle((28,913,512,919),radius=3,fill='#34445b')
    d.rounded_rectangle((28,913,max(29,28+484*(i+p)/len(job['scenes'])),919),radius=3,fill=mint)
    return im

with tempfile.TemporaryDirectory() as tmp:
    d=pathlib.Path(tmp); clips=[]
    for i,scene in enumerate(job['scenes']):
        audio=[np.asarray(a) for _,_,a in pipeline(scene['narration'],voice='af_heart')]
        if not audio: raise RuntimeError('Missing narration')
        wave=np.concatenate(audio)
        sf.write(d/f'{i}.wav',wave,24000)
        duration=len(wave)/24000
        clip=d/f'{i}.mp4'; clips.append(clip)
        frames=max(1,math.ceil(duration*30))
        proc=subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','rgb24','-s','540x960','-r','30','-i','-','-i',str(d/f'{i}.wav'),'-vf','scale=1080:1920:flags=lanczos','-t',str(duration),'-c:v','libx264','-preset','fast','-crf','19','-pix_fmt','yuv420p','-c:a','aac','-b:a','128k','-ar','48000','-movflags','+faststart',str(clip)],stdin=subprocess.PIPE)
        try:
            for frame in range(frames):
                proc.stdin.write(animation_frame(scene,i,frame/30,duration).tobytes())
        finally:
            proc.stdin.close()
        if proc.wait(): raise RuntimeError('Animation encoding failed')
    (d/'concat.txt').write_text('\n'.join("file '"+str(p)+"'" for p in clips))
    target=out/'pilot.mp4'
    run('ffmpeg','-y','-v','error','-f','concat','-safe','0','-i',str(d/'concat.txt'),'-c','copy','-movflags','+faststart',str(target))
    probe=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-show_format','-of','json',str(target)]))
    v=next(s for s in probe['streams'] if s['codec_type']=='video')
    a=next(s for s in probe['streams'] if s['codec_type']=='audio')
    assert (v['width'],v['height'],v['codec_name'],v['pix_fmt'])==(1080,1920,'h264','yuv420p')
    assert a['codec_name']=='aac'
    assert 5<float(probe['format']['duration'])<65
    run('ffmpeg','-v','error','-xerror','-i',str(target),'-f','null','-')
    (out/'quality.json').write_text(json.dumps(probe,indent=2))
