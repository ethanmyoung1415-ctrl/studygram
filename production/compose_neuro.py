import json, pathlib, subprocess, math, os
from PIL import Image,ImageDraw,ImageFont
p=pathlib.Path('production-output')/os.environ['LESSON'];timing=json.loads((p/'timing.json').read_text());W,H=720,1280
manifest=json.loads(pathlib.Path(__file__).with_name('upgrade-queue.json').read_text())
lesson_id=os.environ['LESSON']
matches=[item for item in manifest['lessons']+manifest.get('blood',[]) if item['id']==lesson_id]
if len(matches)!=1:raise ValueError(f'Expected one manifest entry for {lesson_id}')
chapter=matches[0]['chapter']
heading={9:'NERVOUS SYSTEM',10:'SPECIAL SENSES',11:'ENDOCRINE SYSTEM',12:'BLOOD'}.get(chapter,f'CHAPTER {chapter}')
bold='/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf';regular='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
title=ImageFont.truetype(bold,34);label=ImageFont.truetype(bold,22);small=ImageFont.truetype(regular,20);cap=ImageFont.truetype(regular,26)
def wrap(d,s,f,w):
    result=[];line=''
    for word in s.split():
        t=(line+' '+word).strip()
        if line and d.textlength(t,font=f)>w:result.append(line);line=word
        else:line=t
    return result+[line]
# Narration is generated at 24 kHz and padded to complete 24 fps frames.
import wave
with wave.open(str(p/'voice.wav'),'rb') as voice:
    duration=voice.getnframes()/voice.getframerate()
if abs(duration-timing['frames']/24)>1/24000:
    raise ValueError(f'Narration duration mismatch: {duration} seconds')
previous=0.0
for i,seg in enumerate(timing['segments']):
    start,end=seg['start'],seg['end']
    if not (math.isfinite(start) and math.isfinite(end) and abs(start-previous)<=1/24000 and start<end<=duration+1/24000 and seg['text'].strip()):
        raise ValueError(f'Invalid narration timing for segment {i}')
    previous=end
if not timing['segments'] or not 0<=duration-previous<=1/24+1/24000:
    raise ValueError('Narration segments do not cover the audio timeline')
out=p/'master.mp4'
# Invalidate previous approval evidence before attempting a replacement render.
quality_path=p/'quality.json'
quality_path.unlink(missing_ok=True)
# Encode to a staging file so a failed attempt cannot overwrite the last master.
out=p/'master.pending.mp4'
cmd=['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','rgb24','-s','720x1280','-r','24','-i','-','-i',str(p/'voice.wav'),'-vf','scale=1080:1920:flags=lanczos','-c:v','libx264','-crf','17','-preset','fast','-pix_fmt','yuv420p','-c:a','aac','-ar','48000','-movflags','+faststart','-shortest',str(out)]
proc=subprocess.Popen(cmd,stdin=subprocess.PIPE)
count=0;coverage={};omitted={};review_frames=[]
try:
    for i,seg in enumerate(timing['segments']):
        folder=p/f'segment{i}';r=json.loads((folder/'range.json').read_text());anchors=json.loads((folder/'anchors.json').read_text())
        expected_start=round(seg['start']*24)
        expected_end=timing['frames'] if i==len(timing['segments'])-1 else round(seg['end']*24)
        if (r['start'],r['end'])!=(expected_start,expected_end) or r['start']!=count or r['end']<=r['start'] or len(anchors)!=r['end']-r['start']:
            raise ValueError(f'Caption/frame alignment mismatch for segment {i}: {r}, expected {expected_start}:{expected_end}')
        for j,f in enumerate(range(r['start'],r['end'])):
            im=Image.open(folder/f'{f:05d}.png').convert('RGB');assert im.size==(W,H)
            d=ImageDraw.Draw(im)
            d.rectangle((0,0,W,105),fill='#101923');d.text((24,12),'STUDYGRAM / '+heading,font=small,fill='#a0e1d4');d.text((24,45),timing['title'],font=title,fill='white')
            d.rectangle((0,1010,W,H),fill='#101923')
            lines=wrap(d,seg['text'],cap,W-48)
            # Reserve the footer and reject clipped captions rather than approving them.
            if len(lines)>6 or any(d.textlength(line,font=cap)>W-48 for line in lines):
                raise ValueError(f'Caption exceeds safe area in segment {i}')
            for k,line in enumerate(lines):d.text((24,1028+k*34),line,font=cap,fill='white')
            d.text((24,1230),'3D teaching reconstruction · not to scale',font=small,fill='#aab9c7')
            matches=list(anchors[j].items())
            # Space labels vertically and alternate sides; arrows remain tied to projected anchors.
            groups={0:[],1:[]}
            for name,(x,y) in sorted(matches,key=lambda v:(v[1][1],v[0])):
                if not (math.isfinite(x) and math.isfinite(y) and 0<=x<=1 and .12<y<.77):
                    omitted[name]=omitted.get(name,0)+1
                    continue
                groups[0 if x>.5 else 1].append((name,x,y))
            placements=[]
            for side,items in groups.items():
                if len(items)>23:
                    raise ValueError(f'Too many visible labels on side {side}')
                last=88
                for index,(name,x,y) in enumerate(items):
                    ceiling=940-37*(len(items)-index-1)
                    yy=min(ceiling,max(125,int(y*H)-25,last+37))
                    placements.append((name,x,y,side,yy))
                    last=yy
            for name,x,y,side,yy in placements:
                tw=d.textlength(name,font=label)
                if tw+36>W:
                    raise ValueError(f'Label exceeds safe area: {name}')
                bx=12 if side==0 else W-tw-24
                d.rounded_rectangle((bx,yy,bx+tw+12,yy+29),radius=6,fill='#192937')
                d.text((bx+6,yy+1),name,font=label,fill='#b7ece2')
                a=(bx+tw+12 if side==0 else bx,yy+15);b=(x*W,y*H)
                d.line([a,b],fill='#b7ece2',width=2);d.ellipse((b[0]-3,b[1]-3,b[0]+3,b[1]+3),fill='#b7ece2')
                coverage[name]=coverage.get(name,0)+1
            if j in {0, (r['end']-r['start'])//2, r['end']-r['start']-1}:
                review_frames.append((f, im.resize((180,320))))
            proc.stdin.write(im.tobytes());count+=1
finally:proc.stdin.close()
if proc.wait():raise RuntimeError('encoder failed')
assert count==timing['frames']
probe=json.loads(subprocess.check_output(['ffprobe','-v','error','-count_frames','-show_streams','-of','json',str(out)]))
v=next(s for s in probe['streams'] if s['codec_type']=='video');a=next(s for s in probe['streams'] if s['codec_type']=='audio')
assert (v['width'],v['height'],v['codec_name'],v['pix_fmt'])==(1080,1920,'h264','yuv420p') and a['codec_name']=='aac'
encoded_frames=int(v['nb_read_frames'])
if encoded_frames != count:
    raise RuntimeError(f'Encoded frame mismatch: {encoded_frames} != {count}')
subprocess.run(['ffmpeg','-v','error','-xerror','-i',str(out),'-f','null','-'],check=True)
# A label supplied by the scene must appear at least once; partial omissions
# remain review evidence because camera motion can intentionally hide anchors.
never_visible=sorted(set(omitted)-set(coverage))
if never_visible:
    raise ValueError(f'Anatomical anchors never visible: {never_visible}')
if not review_frames:
    raise ValueError('No review frames captured')
cols=3
sheet=Image.new('RGB',(cols*180,math.ceil(len(review_frames)/cols)*344),'#101923')
for index,(frame,thumb) in enumerate(review_frames):
    x=(index%cols)*180;y=(index//cols)*344
    sheet.paste(thumb,(x,y))
    ImageDraw.Draw(sheet).text((x+4,y+320),f'{frame/24:.2f}s',font=small,fill='white')
sheet.save(p/'contact.pending.png')
(p/'contact.pending.png').replace(p/'contact.png')
out.replace(p/'master.mp4')
quality_tmp=p/'quality.pending.json'
quality_tmp.write_text(json.dumps({
    'schema_version': 1, 'lesson': lesson_id,
    'frames': encoded_frames, 'expected_frames': timing['frames'],
    'video': {'width': v['width'], 'height': v['height'],
              'codec': v['codec_name'], 'pixel_format': v['pix_fmt']},
    'audio': {'codec': a['codec_name']},
    'decode_pass': True, 'labels': coverage,
    'omitted_anchor_frames': omitted,
    'visual_review': 'pending', 'schematic': True,
    'contact_sheet': 'contact.png', 'sampled_frames': [f for f,_ in review_frames]
}, indent=2))
quality_tmp.replace(quality_path)
