import pathlib, subprocess, math, json
import numpy as np
import soundfile as sf
from kokoro import KPipeline
from PIL import Image,ImageDraw,ImageFont
p=pathlib.Path('cinematic-output')
pipeline=KPipeline(lang_code='a')
scenes=[("Outer ear","The auricle collects sound. The external auditory canal carries sound waves toward the eardrum."),("Middle ear","The tympanic membrane vibrates. The malleus, incus and stapes transmit these vibrations toward the oval window."),("Inner ear","The cochlea converts vibrations into signals through sensory hair cells. The vestibulocochlear nerve carries auditory information to the brain.")]
font='/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
regular='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
clips=[]
def run(*a):subprocess.run(a,check=True)
for i,(title,narration) in enumerate(scenes):
    audio=np.concatenate([np.asarray(a) for _,_,a in pipeline(narration,voice='af_heart')])
    duration=len(audio)/24000
    sf.write(p/f'{i}.wav',audio,24000)
    image=Image.open(p/f'view{i}.png').convert('RGB')
    n=math.ceil(duration*30)
    target=p/f'clip{i}.mp4'
    proc=subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','rgb24','-s','720x1280','-r','30','-i','-','-i',str(p/f'{i}.wav'),'-vf','scale=1080:1920:flags=lanczos','-t',str(duration),'-c:v','libx264','-preset','fast','-crf','19','-pix_fmt','yuv420p','-c:a','aac','-ar','48000','-movflags','+faststart',str(target)],stdin=subprocess.PIPE)
    words=narration.split()
    chunks=[' '.join(words[j:j+5]) for j in range(0,len(words),5)]
    for f in range(n):
        q=f/max(1,n-1); z=1+.15*q; w,h=image.size; cw,ch=int(w/z),int(h/z)
        frame=image.crop(((w-cw)//2,(h-ch)//2,(w+cw)//2,(h+ch)//2)).resize((w,h),Image.Resampling.LANCZOS)
        d=ImageDraw.Draw(frame)
        d.text((38,45),'STUDYGRAM / HEARING',font=ImageFont.truetype(font,24),fill='#a8f4dc')
        d.text((38,95),title,font=ImageFont.truetype(font,46),fill='white')
        d.rounded_rectangle((28,1040,692,1195),radius=24,fill='#101827')
        caption=chunks[min(len(chunks)-1,int(q*len(chunks)))]
        ff=ImageFont.truetype(font,33)
        lines=[];line=''
        for word in caption.split():
            test=(line+' '+word).strip()
            if line and d.textlength(test,font=ff)>600:lines.append(line);line=word
            else:line=test
        lines.append(line)
        for k,line in enumerate(lines):d.text((48,1065+k*43),line,font=ff,fill='white')
        d.text((38,1220),'Model: Innerscene / CC0 · Overview, not a cutaway',font=ImageFont.truetype(regular,19),fill='#d2dce8')
        proc.stdin.write(frame.tobytes())
    proc.stdin.close()
    if proc.wait():raise RuntimeError('Render failed')
    clips.append(target)
(p/'concat.txt').write_text('\n'.join("file '"+str(x.resolve())+"'" for x in clips))
run('ffmpeg','-y','-v','error','-f','concat','-safe','0','-i',str(p/'concat.txt'),'-c','copy','-movflags','+faststart',str(p/'cinematic-ear.mp4'))
run('ffmpeg','-v','error','-xerror','-i',str(p/'cinematic-ear.mp4'),'-f','null','-')
