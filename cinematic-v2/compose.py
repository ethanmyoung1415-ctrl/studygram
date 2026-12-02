import pathlib, subprocess, math, json
import numpy as np
import soundfile as sf
from kokoro import KPipeline
from PIL import Image,ImageDraw,ImageFont
p=pathlib.Path('cinematic-output')
shots=json.loads((p/'shots.json').read_text())
pipeline=KPipeline(lang_code='a')
# Sentence-level audio segments provide exact caption boundaries.
scenes=[
[('Auricle','The auricle collects sound.'),('Auditory canal','The external auditory canal directs sound to the eardrum.')],
[('Tympanic membrane','The tympanic membrane vibrates.'),('Malleus','The malleus passes the vibration to the incus.'),('Incus','The incus transfers movement to the stapes.'),('Stapes','The stapes pushes against the oval window.'),('Oval window','This sends pressure waves into the inner ear.')],
[('Cochlea','Inside the cochlea, fluid movement bends sensory hair cell bundles.'),('Auditory nerve','Hair cells convert movement into signals carried by the auditory nerve toward the brain.')]]
font='/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
regular='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
W,H=720,1280
titlefont=ImageFont.truetype(font,32);label_font=ImageFont.truetype(font,28);caption_font=ImageFont.truetype(font,31);small=ImageFont.truetype(regular,21)
def run(*a):subprocess.run(a,check=True)
def wrap(draw,text,f,width):
    lines=[];line=''
    for word in text.split():
        test=(line+' '+word).strip()
        if line and draw.textlength(test,font=f)>width:lines.append(line);line=word
        else:line=test
    return lines+[line]
def arrow(d,a,b):
    d.line([a,b],fill='#9af3de',width=4)
    ang=math.atan2(b[1]-a[1],b[0]-a[0])
    d.polygon([b,(b[0]-17*math.cos(ang-.45),b[1]-17*math.sin(ang-.45)),(b[0]-17*math.cos(ang+.45),b[1]-17*math.sin(ang+.45))],fill='#9af3de')
clips=[]
for i,parts in enumerate(scenes):
    audio=[];ends=[];total=0
    for label,text in parts:
        samples=np.concatenate([np.asarray(a) for _,_,a in pipeline(text,voice='af_heart')])
        assert len(samples)>1000
        samples=np.concatenate([samples,np.zeros(2400,dtype=np.float32)])
        audio.append(samples);total+=len(samples);ends.append(total/24000)
    wave=np.concatenate(audio);duration=len(wave)/24000
    assert np.max(np.abs(wave))>.01,'Narration silent'
    sf.write(p/f'{i}.wav',wave,24000)
    frames=shots[i]['frames'];images=[Image.open(p/x['file']).convert('RGB').resize((W,H),Image.Resampling.LANCZOS) for x in frames]
    target=p/f'clip{i}.mp4';n=math.ceil(duration*30)
    proc=subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r','30','-i','-','-i',str(p/f'{i}.wav'),'-vf','scale=1080:1920:flags=lanczos','-t',str(duration),'-c:v','libx264','-preset','fast','-crf','19','-pix_fmt','yuv420p','-c:a','aac','-ar','48000','-movflags','+faststart',str(target)],stdin=subprocess.PIPE)
    try:
        for f in range(n):
            t=f/30;pos=min(len(images)-1,f/max(1,n-1)*(len(images)-1));a=int(pos);b=min(a+1,len(images)-1);q=pos-a
            im=Image.blend(images[a],images[b],q)
            d=ImageDraw.Draw(im)
            idx=next((j for j,end in enumerate(ends) if t<end),len(parts)-1);label,text=parts[idx]
            d.rectangle((0,0,W,115),fill='#101827')
            d.text((28,19),'STUDYGRAM / HEARING',font=small,fill='#a8f4dc')
            d.text((28,51),['Outer ear','Middle ear','Inner ear'][i],font=titlefont,fill='white')
            # Anchor arrows only to confirmed mesh-name matches.
            ca=frames[a]['labels'].get(label);cb=frames[b]['labels'].get(label)
            if ca and cb:
                x=(ca[0]*(1-q)+cb[0]*q)*W;y=(ca[1]*(1-q)+cb[1]*q)*H
                tw=d.textlength(label,font=label_font);bx=25 if x>W/2 else W-tw-45;by=max(145,min(890,y-100))
                d.rounded_rectangle((bx,by,bx+tw+20,by+48),radius=12,fill='#16283c')
                d.text((bx+10,by+6),label,font=label_font,fill='#a8f4dc')
                start=(bx+tw+20,by+24) if x>W/2 else (bx,by+24)
                arrow(d,start,(x,y));d.ellipse((x-8,y-8,x+8,y+8),outline='#a8f4dc',width=3)
            else:
                d.rounded_rectangle((28,135,W-28,187),radius=12,fill='#16283c')
                d.text((43,145),label+' · key term',font=label_font,fill='#a8f4dc')
            d.rectangle((0,1030,W,H),fill='#101827')
            for k,line in enumerate(wrap(d,text,caption_font,W-56)):d.text((28,1053+k*40),line,font=caption_font,fill='white')
            d.text((28,1217),'Innerscene CC0 model · adapted views',font=small,fill='#aebdd0')
            d.rectangle((28,1257,W-28,1263),fill='#34445b')
            d.rectangle((28,1257,28+(W-56)*(i+f/max(1,n-1))/3,1263),fill='#a8f4dc')
            proc.stdin.write(im.tobytes())
    finally:proc.stdin.close()
    if proc.wait():raise RuntimeError('Encoding failed')
    clips.append(target)
(p/'concat.txt').write_text('\n'.join("file '"+str(x.resolve())+"'" for x in clips))
target=p/'cinematic-ear-v2.mp4'
run('ffmpeg','-y','-v','error','-f','concat','-safe','0','-i',str(p/'concat.txt'),'-c','copy','-movflags','+faststart',str(target))
probe=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-show_format','-of','json',str(target)]))
v=next(x for x in probe['streams'] if x['codec_type']=='video');a=next(x for x in probe['streams'] if x['codec_type']=='audio')
assert (v['width'],v['height'],v['codec_name'],v['pix_fmt'])==(1080,1920,'h264','yuv420p')
assert a['codec_name']=='aac' and 10<float(probe['format']['duration'])<90
run('ffmpeg','-v','error','-xerror','-i',str(target),'-f','null','-')
(p/'quality-v2.json').write_text(json.dumps({'probe':probe,'matched_labels':[s['matched'] for s in shots]},indent=2))
