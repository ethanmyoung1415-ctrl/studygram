import json, pathlib, math
import numpy as np
import soundfile as sf
from kokoro import KPipeline
p=pathlib.Path('cinematic-output');p.mkdir(exist_ok=True)
scenes=[
[('Auricle','The auricle collects sound and directs it into the external auditory canal.')],
[('Auditory canal','Sound waves travel through the curved auditory canal to the tympanic membrane, or eardrum.')],
[('Tympanic membrane','The eardrum vibrates.'),('Malleus','The malleus transfers movement to the incus.'),('Incus','The incus moves the stapes.'),('Stapes','The stapes pushes on the oval window.')],
[('Oval window','Here is the cochlea shown uncoiled to reveal its internal chambers. The stapes drives the oval window.'),('Scala vestibuli','Pressure changes propagate through the fluid of the scala vestibuli.'),('Basilar membrane','A traveling wave moves the basilar membrane beneath the cochlear duct.'),('Scala tympani','The scala tympani connects with the scala vestibuli at the apex.'),('Round window','The round window allows pressure displacement. Now we can examine the organ of Corti.')],
[('Basilar membrane','The basilar membrane moves up and down inside the organ of Corti.'),('Inner hair cells','There is one row of inner hair cells.'),('Outer hair cells','Three rows of outer hair cells help amplify cochlear motion.'),('Tectorial membrane','Relative movement of the tectorial membrane and hair cell bundles helps stimulate the cells.'),('Stereocilia','Bending the stereocilia toward their tallest row opens mechanically gated ion channels.'),('Auditory nerve','Inner hair cells release neurotransmitter, activating sensory neurons that carry signals to the brain.')]]
pipe=KPipeline(lang_code='a');meta=[]
for i,parts in enumerate(scenes):
    chunks=[];segments=[];total=0
    for label,text in parts:
        a=np.concatenate([np.asarray(a,dtype=np.float32) for _,_,a in pipe(text,voice='af_heart')])
        assert len(a)>1000 and np.max(np.abs(a))>.01
        a=np.concatenate([a,np.zeros(3600,dtype=np.float32)])
        start=total/24000;total+=len(a)
        segments.append({'label':label,'text':text,'start':start,'end':total/24000})
        chunks.append(a)
    audio=np.concatenate(chunks);frames=math.ceil(len(audio)/1000)
    audio=np.pad(audio,(0,frames*1000-len(audio)))
    sf.write(p/f'{i}.wav',audio,24000)
    meta.append({'frames':frames,'segments':segments})
(p/'timing.json').write_text(json.dumps(meta,indent=2))
