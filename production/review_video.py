"""Generate review evidence, never automatic visual approval.
Usage: python production/review_video.py master.mp4 review-dir
Requires ffmpeg and ffprobe on PATH.
"""
import json
import pathlib
import subprocess
import sys

def run(*args):
    return subprocess.check_output(args, text=True)

def review(source, destination):
    destination.mkdir(parents=True, exist_ok=True)
    probe = json.loads(run("ffprobe", "-v", "error", "-show_streams",
                           "-show_format", "-of", "json", str(source)))
    duration = float(probe["format"]["duration"])
    if duration <= 0:
        raise ValueError("Invalid duration")
    times = [duration * (i + 0.5) / 12 for i in range(12)]
    for i, t in enumerate(times):
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(t),
                        "-i", str(source), "-frames:v", "1", "-vf",
                        "scale=540:-2", str(destination / f"frame-{i:02}.png")],
                       check=True)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-framerate", "1",
                    "-i", str(destination / "frame-%02d.png"), "-vf",
                    "tile=4x3", "-frames:v", "1",
                    str(destination / "contact.png")], check=True)
    probe["review_sample_seconds"] = times
    probe["visual_approval"] = False
    probe["manual_checks"] = ["anatomy", "label anchors", "motion",
                              "narration accuracy", "caption synchronization"]
    (destination / "timing.json").write_text(json.dumps(probe, indent=2))
    audio = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(source),
                            "-vn", "-af", "silencedetect=n=-35dB:d=0.35",
                            "-f", "null", "-"], capture_output=True, text=True,
                           check=True)
    (destination / "audio-timing.txt").write_text(audio.stderr)
    return probe

if __name__ == "__main__":
    review(pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2]))
