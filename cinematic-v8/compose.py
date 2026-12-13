import json, pathlib, subprocess, math, os
from PIL import Image,ImageDraw,ImageFont,ImageEnhance,ImageFilter
p=pathlib.Path('cinematic-output')
timing=json.loads((p/'timing.json').read_text())
W,H=720,1280
font=os.environ.get('STUDYGRAM_BOLD_FONT','/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf')
regular=os.environ.get('STUDYGRAM_REGULAR_FONT','/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf')
big=ImageFont.truetype(font,38);label_font=ImageFont.truetype(font,27);caption=ImageFont.truetype(regular,32);small=ImageFont.truetype(regular,21)
titles=['The outer ear','Sound through the canal','The middle ear','Cochlea · uncoiled view','Organ of Corti']
def run(*args):subprocess.run(args,check=True)
def wrap(d,text,f,width):
    lines=[];line=''
    for word in text.split():
        test=(line+' '+word).strip()
        if line and d.textlength(test,font=f)>width:lines.append(line);line=word
        else:line=test
    return lines+[line]
def arrow(d,a,b):
    d.line([a,b],fill='#172330',width=8);d.line([a,b],fill='#b7ece2',width=3)
    theta=math.atan2(b[1]-a[1],b[0]-a[0])
    d.polygon([b,(b[0]-14*math.cos(theta-.5),b[1]-14*math.sin(theta-.5)),(b[0]-14*math.cos(theta+.5),b[1]-14*math.sin(theta+.5))],fill='#b7ece2')
clips=[]
for i,shot in enumerate(timing):
    folder=p/f'shot{i}';coords=json.loads((folder/'anchors.json').read_text())
    assert len(coords)==shot['frames']
    target=p/f'clip{i}.mp4'
    proc=subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r','24','-i','-','-i',str(p/f'{i}.wav'),'-vf','scale=1080:1920:flags=lanczos','-c:v','libx264','-preset','fast','-crf','17','-pix_fmt','yuv420p','-c:a','aac','-ar','48000','-movflags','+faststart','-shortest',str(target)],stdin=subprocess.PIPE)
    try:
        for f in range(shot['frames']):
            im=Image.open(folder/f'{f:05d}.png').convert('RGB').resize((W,H),Image.Resampling.LANCZOS)
            im=ImageEnhance.Color(im).enhance(1.02).filter(ImageFilter.UnsharpMask(radius=.8,percent=25,threshold=5))
            d=ImageDraw.Draw(im);t=f/24
            seg=next((s for s in shot['segments'] if t<s['end']),shot['segments'][-1]);label=seg['label']
            d.rectangle((0,0,W,118),fill='#101923')
            d.text((28,16),'STUDYGRAM  /  HEARING',font=small,fill='#9ad5cb');d.text((28,48),titles[i],font=big,fill='white')
            d.rectangle((0,1030,W,H),fill='#101923')
            for k,line in enumerate(wrap(d,seg['text'],caption,W-56)):d.text((28,1046+k*39),line,font=caption,fill='white')
            note='3D teaching reconstruction · not to scale' if i in (1,3,4) else 'Innerscene model · illustrative anatomy'
            d.text((28,1220),note,font=small,fill='#aab9c7')
            pos=coords[f].get(label)
            if pos:
                x,y=pos[0]*W,pos[1]*H;tw=d.textlength(label,font=label_font);bx=26 if x>W/2 else W-tw-46;by=max(140,min(910,y-85))
                d.rounded_rectangle((bx,by,bx+tw+20,by+45),radius=9,fill='#192937')
                d.text((bx+10,by+6),label,font=label_font,fill='#b7ece2')
                arrow(d,(bx+tw+20 if x>W/2 else bx,by+22),(x,y))
            else:d.text((28,133),label,font=label_font,fill='#b7ece2',stroke_width=2,stroke_fill='#18232f')
            d.rectangle((28,1257,W-28,1262),fill='#34445b')
            d.rectangle((28,1257,28+(W-56)*(i+f/max(1,shot['frames']-1))/len(timing),1262),fill='#9ad5cb')
            proc.stdin.write(im.tobytes())
    finally:proc.stdin.close()
    if proc.wait():raise RuntimeError('encode failed')
    clips.append(target)
(p/'concat.txt').write_text('\n'.join("file '"+str(x.resolve())+"'" for x in clips))
target=p/'cinematic-ear-v8.mp4'
run('ffmpeg','-y','-v','error','-f','concat','-safe','0','-i',str(p/'concat.txt'),'-c','copy','-movflags','+faststart',str(target))
probe=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-show_format','-of','json',str(target)]))
v=next(x for x in probe['streams'] if x['codec_type']=='video');a=next(x for x in probe['streams'] if x['codec_type']=='audio')
assert (v['width'],v['height'],v['codec_name'],v['pix_fmt'])==(1080,1920,'h264','yuv420p')
assert a['codec_name']=='aac' and v['r_frame_rate']=='24/1'
run('ffmpeg','-v','error','-xerror','-i',str(target),'-f','null','-')
(p/'quality-v8.json').write_text(json.dumps({'probe':probe,'rendered_frames':sum(s['frames'] for s in timing),'interpolated_frames':0,'schematic_shots':[1,3,4]},indent=2))
