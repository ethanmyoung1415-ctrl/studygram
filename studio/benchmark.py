from pathlib import Path
import json, subprocess, numpy as np, soundfile as sf
from kokoro import KPipeline
ROOT = Path(__file__).resolve().parent
PUBLIC = ROOT / "public"
PUBLIC.mkdir(exist_ok=True)
scenes = [
("THE ELECTRICAL SIGNAL","Every movement starts with electrical signals. Here is how a neuron generates an action potential.","hook"),
("RESTING POTENTIAL","At rest, the inside of the neuron is negative relative to the outside, typically around minus seventy millivolts.","rest"),
("THRESHOLD","When a stimulus reaches threshold, voltage-gated sodium channels open.","threshold"),
("DEPOLARIZATION","Sodium ions rush into the neuron. The membrane potential rapidly becomes more positive.","na"),
("REPOLARIZATION","Sodium channels inactivate, and potassium channels open. Potassium leaves the cell, bringing the voltage back down.","k"),
("REFRACTORY PERIOD","Potassium channels close slowly, causing a brief undershoot. During the refractory period, another action potential is impossible or harder to trigger.","ref"),
("SALTATORY CONDUCTION","In a myelinated axon, the signal is regenerated at gaps called nodes of Ranvier. This speeds up conduction.","axon"),
("QUICK RECALL","Which ion enters the neuron during depolarization? Sodium. Which ion leaves during repolarization? Potassium.","recall")]
p=KPipeline(lang_code="a",device="cpu",repo_id="hexgrad/Kokoro-82M")
out=[]; cursor=0
for i,(title,script,kind) in enumerate(scenes):
    print("Narrating:",title,flush=True)
    chunks=[]; captions=[]; offset=0
    for result in p(script,voice="af_heart",speed=1.05):
        audio=result[2]
        if audio is None: continue
        a=audio.detach().cpu().numpy().reshape(-1)
        chunks.append(a)
        captions.append({"text":result[0],"start":offset/24000,"end":(offset+len(a))/24000})
        offset+=len(a)
    if not chunks: raise RuntimeError("No narration generated")
    audio=np.concatenate(chunks+[np.zeros(9600,dtype=np.float32)])
    frames=int(np.ceil(len(audio)/24000*30))
    sf.write(PUBLIC/f"scene-{i}.wav",audio,24000)
    out.append({"title":title,"script":script,"kind":kind,"frames":frames,"start":cursor,"audio":f"scene-{i}.wav","captions":captions})
    cursor+=frames
props=ROOT/"benchmark-props.json"
props.write_text(json.dumps({"scenes":out},indent=2),encoding="utf-8")
subprocess.run(["node",str(ROOT/"node_modules/@remotion/cli/remotion-cli.js"),"render",str(ROOT/"benchmark.jsx"),"Benchmark",str(ROOT/"benchmark-render.mp4"),"--props="+str(props),"--codec=h264","--crf=18","--concurrency=2"],cwd=ROOT,check=True)
subprocess.run(["ffmpeg","-y","-i",str(ROOT/"benchmark-render.mp4"),"-c:v","libx264","-crf","18","-preset","fast","-vf","scale=in_range=auto:out_range=tv,format=yuv420p,setparams=range=limited","-pix_fmt","yuv420p","-color_range","tv","-c:a","aac","-b:a","192k","-movflags","+faststart",str(ROOT/"benchmark.mp4")],check=True)
print("READY:",ROOT/"benchmark.mp4")
