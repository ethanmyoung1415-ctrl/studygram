import argparse, json, pathlib, math, os
from batch_narration import narration_jobs
import numpy as np
import soundfile as sf
from kokoro import KPipeline
p=pathlib.Path('production-output');p.mkdir(exist_ok=True)
manifest=json.loads(pathlib.Path('production/upgrade-queue.json').read_text())
parser=argparse.ArgumentParser()
parser.add_argument('ids', nargs='*', default=None)
args=parser.parse_args()
ids=args.ids or ['2','4','5']
renderer=pathlib.Path('production/render_neuro.py').read_text(encoding='utf-8')
jobs=narration_jobs(manifest,renderer,ids)
by_id={item['id']:item for item in manifest['lessons']+manifest.get('blood',[])}
pipe=KPipeline(lang_code='a')
for lesson_id in ids:
    lesson=by_id[lesson_id]
    folder=p/lesson['id'];folder.mkdir(exist_ok=True)
    # Preserve each original lesson point; expand abbreviations for pronunciation only.
    segments=[];chunks=[];total=0
    for job in jobs:
        if job['lesson'] != lesson_id:continue
        point=job['text']
        spoken=point.replace('Na+','Sodium').replace('K+','Potassium').replace('→',' then ').replace('Nissl','Nissl')
        audio=np.concatenate([np.asarray(x,dtype=np.float32) for _,_,x in pipe(spoken,voice='af_heart')])
        if len(audio)<=1000 or not np.all(np.isfinite(audio)) or np.max(np.abs(audio))<=.01:
            raise ValueError(f'Invalid audio for {lesson_id} segment {job["segment"]}')
        audio=np.concatenate([audio,np.zeros(4800,dtype=np.float32)])
        start=total;total+=len(audio)
        segments.append({'text':point,'start':start/24000,'end':total/24000})
        chunks.append(audio)
    wave=np.concatenate(chunks);count=math.ceil(len(wave)/1000);wave=np.pad(wave,(0,count*1000-len(wave)))
    sf.write(folder/'voice.wav',wave,24000)
    (folder/'timing.json').write_text(json.dumps({'title':lesson['title'],'frames':count,'segments':segments},indent=2))
