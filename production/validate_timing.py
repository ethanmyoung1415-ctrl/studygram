"""Validate timing consumed by render_neuro before expensive rendering."""
import argparse
import json
import math
from pathlib import Path

def validate(timing, fps=24):
    segments = timing["segments"]
    frames = timing["frames"]
    if not isinstance(frames, int) or isinstance(frames, bool) or frames <= 0 or not segments:
        raise ValueError("Expected positive frame count and nonempty segments")
    previous = 0
    for i, seg in enumerate(segments):
        start, end = seg["start"], seg["end"]
        if not all(math.isfinite(x) for x in (start, end)) or start < 0 or end <= start:
            raise ValueError(f"Invalid timestamps in segment {i}")
        first = round(start * fps)
        last = frames if i == len(segments)-1 else round(end * fps)
        if first != previous or last <= first or last > frames:
            raise ValueError(f"Frame gap, overlap or empty segment {i}: {first}:{last}")
        if i == len(segments)-1 and abs(end * fps - frames) > 1:
            raise ValueError("Final narration timestamp differs from frame count")
        previous = last
    return frames

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("timing", type=Path)
    args = parser.parse_args()
    print(f"Validated {validate(json.loads(args.timing.read_text()))} frames")
