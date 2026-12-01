"""Local worker: watches the checked-out benchmark source, renders changes, validates output.
Never executes model-generated code, pulls remote code, pushes, or publishes unattended.
"""
from pathlib import Path
import argparse, hashlib, json, subprocess, sys, time, os, datetime
ROOT=Path(__file__).resolve().parent
OUT=ROOT/"worker-output"
OUT.mkdir(exist_ok=True)
def write(name,data):
    p=OUT/name
    tmp=p.with_suffix(".tmp")
    tmp.write_text(json.dumps(data,indent=2),encoding="utf-8")
    tmp.replace(p)
def now(): return datetime.datetime.now(datetime.timezone.utc).isoformat()
def fingerprint():
    h=hashlib.sha256()
    for name in ("benchmark.py","benchmark.jsx"):
        h.update((ROOT/name).read_bytes())
    return h.hexdigest()
def run():
    write("status.json",{"state":"rendering","at":now()})
    with (OUT/"render.log").open("w",encoding="utf-8") as log:
        subprocess.run([sys.executable,str(ROOT/"benchmark.py")],cwd=ROOT,stdout=log,stderr=subprocess.STDOUT,check=True,timeout=3600)
    video=ROOT/"benchmark.mp4"
    info=json.loads(subprocess.check_output(["ffprobe","-v","error","-show_streams","-show_format","-of","json",str(video)],text=True))
    v=next(s for s in info["streams"] if s["codec_type"]=="video")
    a=next(s for s in info["streams"] if s["codec_type"]=="audio")
    checks={"vertical_hd":(v["width"],v["height"])==(1080,1920),"h264":v["codec_name"]=="h264","aac":a["codec_name"]=="aac","pixel_format":v.get("pix_fmt")=="yuv420p","fps_30":v.get("avg_frame_rate")=="30/1","duration_15_to_120":15<=float(info["format"]["duration"])<=120}
    decode=subprocess.run(["ffmpeg","-v","error","-xerror","-i",str(video),"-f","null","-"],capture_output=True,text=True,timeout=300)
    checks["decodes"]=decode.returncode==0
    subprocess.run(["ffmpeg","-y","-v","error","-i",str(video),"-vf","fps=1/6,scale=270:480,tile=4x3","-frames:v","1",str(OUT/"contact.jpg")],check=True,timeout=300)
    report={"at":now(),"source_hash":fingerprint(),"checks":checks,"technical_pass":all(checks.values()),"duration":float(info["format"]["duration"]),"bytes":video.stat().st_size,"creative_and_scientific_review":"required"}
    write("report.json",report)
    write("status.json",{"state":"review_required" if report["technical_pass"] else "failed_checks","at":now()})
    print(json.dumps(report,indent=2),flush=True)
def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--watch",action="store_true",help="Watch local source files, not remote repository")
    args=parser.parse_args()
    last=None
    while True:
        sig=fingerprint()
        if sig!=last:
            last=sig
            try: run()
            except Exception as exc:
                write("status.json",{"state":"error","at":now(),"error":str(exc)})
                print("Render failed:",exc,flush=True)
                if not args.watch: return 1
        if not args.watch: return 0
        time.sleep(15)
if __name__=="__main__": raise SystemExit(main())
