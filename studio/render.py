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
with tempfile.TemporaryDirectory() as tmp:
    d=pathlib.Path(tmp); clips=[]
    for i,scene in enumerate(job['scenes']):
        audio=[np.asarray(a) for _,_,a in pipeline(scene['narration'],voice='af_heart')]
        if not audio: raise RuntimeError('Missing narration')
        wave=np.concatenate(audio)
        sf.write(d/f'{i}.wav',wave,24000)
        duration=len(wave)/24000
        im=Image.new('RGB',(1080,1920),'#101827'); dr=ImageDraw.Draw(im)
        dr.rounded_rectangle((65,110,1015,1810),radius=44,fill='#17263a')
        dr.text((115,170),'STUDYGRAM  /  ANATOMY',font=ImageFont.truetype(bold,40),fill='#a8f4dc')
        dr.text((115,250),f'{i+1:02d} / {len(job["scenes"]):02d}',font=ImageFont.truetype(font,36),fill='#c6d1e1')
        f=ImageFont.truetype(bold,76); y=350
        for line in wrap(dr,scene['heading'],f,850): dr.text((115,y),line,font=f,fill='#ffffff'); y+=92
        y+=100; f=ImageFont.truetype(font,52)
        for line in wrap(dr,scene['caption'],f,850): dr.text((115,y),line,font=f,fill='#a8f4dc'); y+=68
        dr.rounded_rectangle((115,1660,965,1680),radius=10,fill='#34445b')
        dr.rounded_rectangle((115,1660,115+int(850*(i+1)/len(job['scenes'])),1680),radius=10,fill='#a8f4dc')
        im.save(d/f'{i}.png')
        clip=d/f'{i}.mp4'; clips.append(clip)
        run('ffmpeg','-y','-v','error','-loop','1','-framerate','30','-i',str(d/f'{i}.png'),'-i',str(d/f'{i}.wav'),'-t',str(duration),'-c:v','libx264','-preset','fast','-pix_fmt','yuv420p','-c:a','aac','-b:a','128k','-ar','48000','-movflags','+faststart',str(clip))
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
