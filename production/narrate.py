import json, pathlib, math, os
import numpy as np
import soundfile as sf
from kokoro import KPipeline
p=pathlib.Path('production-output');p.mkdir(exist_ok=True)
manifest=json.loads(pathlib.Path('production/upgrade-queue.json').read_text())
ids={'2','4','5'}
pipe=KPipeline(lang_code='a')
for lesson in manifest['lessons']:
    if lesson['id'] not in ids:continue
    folder=p/lesson['id'];folder.mkdir(exist_ok=True)
    # Preserve each original lesson point; expand abbreviations for pronunciation only.
    segments=[];chunks=[];total=0
    for point in lesson['body']:
        spoken=point.replace('Na+','Sodium').replace('K+','Potassium').replace('→',' then ').replace('Nissl','Nissl')
        audio=np.concatenate([np.asarray(x,dtype=np.float32) for _,_,x in pipe(spoken,voice='af_heart')])
        assert len(audio)>1000 and np.max(np.abs(audio))>.01
        audio=np.concatenate([audio,np.zeros(4800,dtype=np.float32)])
        start=total;total+=len(audio)
        segments.append({'text':point,'start':start/24000,'end':total/24000})
        chunks.append(audio)
    wave=np.concatenate(chunks);count=math.ceil(len(wave)/1000);wave=np.pad(wave,(0,count*1000-len(wave)))
    sf.write(folder/'voice.wav',wave,24000)
    (folder/'timing.json').write_text(json.dumps({'title':lesson['title'],'frames':count,'segments':segments},indent=2))
