import pathlib, subprocess, json, math
import numpy as np
import soundfile as sf
from kokoro import KPipeline
from PIL import Image, ImageDraw, ImageFont
root=pathlib.Path('quality-output')
out=root/'anatomy'
out.mkdir(exist_ok=True)
pipeline=KPipeline(lang_code='a')
script="This is the cochlea, a spiral shaped structure in the inner ear. Vibrations from the stapes enter at the oval window and produce waves in cochlear fluid. Inside the cochlea, movement of the basilar membrane bends sensory hair cell bundles. These hair cells convert mechanical movement into signals that travel through the auditory nerve to the brain."
parts=["This is the cochlea, a spiral shaped structure in the inner ear.","Vibrations from the stapes enter at the oval window and produce waves in cochlear fluid.","Inside the cochlea, movement of the basilar membrane bends sensory hair cell bundles.","These hair cells convert mechanical movement into signals that travel through the auditory nerve to the brain."]
captions=["Cochlea | Inner ear","Stapes → oval window → fluid waves","Basilar membrane → sensory hair cells","Auditory nerve → brain"]
def run(*args):subprocess.run(args,check=True)
base=Image.open(root/'cochlea.png').convert('RGB')
font='/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
font2='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
clips=[]
for i,(text,caption) in enumerate(zip(parts,captions)):
    wave=np.concatenate([np.asarray(a) for _,_,a in pipeline(text,voice='af_heart')])
    seconds=len(wave)/24000
    sf.write(out/f'{i}.wav',wave,24000)
    target=out/f'{i}.mp4'
    frames=math.ceil(seconds*30)
    proc=subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','rgb24','-s','1080x1920','-r','30','-i','-','-i',str(out/f'{i}.wav'),'-t',str(seconds),'-c:v','libx264','-preset','veryfast','-crf','20','-pix_fmt','yuv420p','-c:a','aac','-ar','48000','-movflags','+faststart',str(target)],stdin=subprocess.PIPE)
    try:
        for f in range(frames):
            p=f/max(1,frames-1)
            if i<2:
                zoom=1+.15*p
                w,h=base.size
                cw,ch=int(w/zoom),int(h/zoom)
                im=base.crop(((w-cw)//2,(h-ch)//2,(w+cw)//2,(h+ch)//2)).resize((1080,1920),Image.Resampling.BILINEAR)
                d=ImageDraw.Draw(im)
                d.rounded_rectangle((65,300,370,385),radius=20,fill='#172435')
                d.text((90,321),'COCHLEA',font=ImageFont.truetype(font,42),fill='#f9dcba')
                d.line([(370,342),(470,342),(510,600)],fill='#f9dcba',width=4)
            else:
                im=Image.new('RGB',(1080,1920),'#101827');d=ImageDraw.Draw(im)
                # Enlarged schematic, not a microscopic scan
                d.text((70,280),'ENLARGED SCHEMATIC',font=ImageFont.truetype(font,34),fill='#a8f4dc')
                for k in range(5):
                    x=150+k*190;y=900+int(22*math.sin(f/8+k*.6))
                    d.rounded_rectangle((x-45,y-210,x+45,y),radius=35,fill='#c9936f',outline='#ffe1bb',width=4)
                    for j in range(5):
                        xx=x-32+j*16;tilt=20*math.sin(f/8+k*.6)
                        d.line((xx,y-210,xx+tilt,y-300-j*8),fill='#f9cc80',width=10)
                    path=[(x,y),(x,1100),(540,1290)]
                    d.line(path,fill='#6cb7c0',width=8)
                    if i==3:
                        q=(p*3+k*.13)%1
                        a,b=(path[0],path[1]) if q<.5 else (path[1],path[2]);q=(q*2)%1
                        xx=a[0]+(b[0]-a[0])*q;yy=a[1]+(b[1]-a[1])*q
                        d.ellipse((xx-12,yy-12,xx+12,yy+12),fill='#a8f4dc')
                d.line([(70,920),(1010,920)],fill='#8ba7c3',width=12)
                d.text((70,460),'Sensory hair cells',font=ImageFont.truetype(font,45),fill='white')
                d.text((70,1000),'Basilar membrane',font=ImageFont.truetype(font2,37),fill='white')
                d.text((340,1320),'Nerve fibers',font=ImageFont.truetype(font2,37),fill='#a8f4dc')
            d=ImageDraw.Draw(im)
            d.rectangle((0,0,1080,155),fill='#101827')
            d.text((60,50),'STUDYGRAM  /  HEARING',font=ImageFont.truetype(font,39),fill='#a8f4dc')
            d.rectangle((0,1510,1080,1920),fill='#101827')
            d.text((60,1550),caption,font=ImageFont.truetype(font,37),fill='white')
            d.text((60,1710),'IE-Map / David et al. • CC BY 4.0',font=ImageFont.truetype(font2,30),fill='#acb9ce')
            d.text((60,1760),'Adapted geometry; false color and schematic motion',font=ImageFont.truetype(font2,27),fill='#acb9ce')
            d.rectangle((60,1850,1020,1860),fill='#314359')
            d.rectangle((60,1850,60+960*(i+p)/len(parts),1860),fill='#a8f4dc')
            proc.stdin.write(im.tobytes())
    finally:proc.stdin.close()
    if proc.wait():raise RuntimeError('Encoding failed')
    clips.append(target)
concat=out/'concat.txt'
concat.write_text('\n'.join("file '"+str(p.resolve())+"'" for p in clips))
target=root/'real-anatomy-pilot.mp4'
run('ffmpeg','-y','-v','error','-f','concat','-safe','0','-i',str(concat),'-c','copy','-movflags','+faststart',str(target))
probe=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-show_format','-of','json',str(target)]))
v=next(x for x in probe['streams'] if x['codec_type']=='video');a=next(x for x in probe['streams'] if x['codec_type']=='audio')
assert (v['width'],v['height'],v['codec_name'],v['pix_fmt'])==(1080,1920,'h264','yuv420p')
assert a['codec_name']=='aac'
run('ffmpeg','-v','error','-xerror','-i',str(target),'-f','null','-')
(root/'real-anatomy-quality.json').write_text(json.dumps(probe,indent=2))
